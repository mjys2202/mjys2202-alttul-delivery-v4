from pathlib import Path
import streamlit as st
from calculator import METHODS, Method, compare, monthly
from ai_parser import PROMPT, parse_json
from ocr_parser import read_image, extract
st.set_page_config(page_title='알뜰배달단',page_icon='🛵',layout='centered')
st.markdown('''<style>.block-container{max-width:850px;padding-top:2rem} [data-testid="stMetric"]{border:1px solid #dbe4ed;border-radius:14px;padding:12px}</style>''',unsafe_allow_html=True)
st.image(str(Path(__file__).with_name('logo.webp')),width=100)
st.title('알뜰배달단')
st.caption('장바구니 한 번으로 배달비 · 쿠폰 · 멤버십 비교')
def won(x): return f'{x:,}원'
def put(k,v):
    if v is not None and type(v) is int and 0<=v<=100000000: st.session_state[k]=v
mode=st.radio('입력 방법',['직접 입력','OCR 사진 분석','ChatGPT 결과 가져오기'],horizontal=True)
if mode=='OCR 사진 분석':
    st.info('사진은 이 앱 서버에서 문자 인식합니다. 주소와 전화번호는 가려 주세요. OCR은 가격 후보만 추출합니다.')
    files=st.file_uploader('장바구니 및 결제 사진 (최대 4장)',type=['jpg','jpeg','png','webp'],accept_multiple_files=True)
    if st.button('무료 OCR 실행'):
        try:
            if not 1<=len(files)<=4 or sum(f.size for f in files)>20*1024*1024: raise ValueError('사진 1~4장, 총 20MB 이하로 선택하세요.')
            with st.spinner('문자 인식 중...'):
                text='\n'.join(read_image(f.getvalue()) for f in files)
            st.session_state.ocr_text=text
            st.session_state.extracted=extract(text)
        except Exception as e: st.error(f'OCR 실패: {e}. ChatGPT 또는 직접 입력을 이용하세요.')
    if 'ocr_text' in st.session_state:
        st.text_area('OCR 원문 (확인용)',st.session_state.ocr_text,height=180,disabled=True)
if mode=='ChatGPT 결과 가져오기':
    st.markdown('[ChatGPT 열기](https://chatgpt.com/) — 사진과 아래 프롬프트를 함께 보내고 응답 JSON을 복사하세요. 개인정보는 가려 주세요.')
    st.code(PROMPT,language=None)
    raw=st.text_area('ChatGPT JSON 붙여넣기',height=200)
    if st.button('JSON 검증'):
        try: st.session_state.extracted=parse_json(raw); st.success('JSON 형식 확인 완료')
        except Exception as e: st.error(f'입력 오류: {e}')
if mode!='직접 입력' and 'extracted' in st.session_state:
    data=st.session_state.extracted
    st.json(data)
    st.caption('null은 미확인입니다. 금액과 주문 일치 여부를 확인하세요. 반영하면 기존 주문 조건을 초기화합니다.')
    if st.button('확인한 정보를 계산기에 반영'):
        st.session_state.restaurant=data.get('restaurant') or ''
        for n in METHODS:
            st.session_state[n+'enabled']=False
            st.session_state[n+'coupon']=n in data.get('coupon_methods',[])
            for field in ['minimum','regular','member']: st.session_state[n+field]=None
        for k in ['food','discount','threshold']: st.session_state[k]=None
        for i in range(3):
            st.session_state[f'extra_name{i}']=''; st.session_state[f'extra_price{i}']=0
        put('food',data.get('food_total')); put('discount',data.get('coupon_discount')); put('threshold',data.get('coupon_minimum'))
        for d in data.get('delivery',[]):
            n=d['name']
            for field in ['minimum','regular','member']: put(n+field,d.get(field))
        st.session_state.confirm=False
        st.success('반영 완료. 누락된 조건을 입력하고 비교할 방식을 선택하세요.')
    if st.button('추출 결과 지우기'):
        st.session_state.pop('extracted',None); st.session_state.pop('ocr_text',None); st.rerun()
st.header('1. 주문 조건')
st.text_input('음식점명 (선택)',key='restaurant')
def amount(label,k,default=None): return st.number_input(label,min_value=0,max_value=100000000,value=default if k not in st.session_state else None,step=100,key=k)
food=amount('현재 음식 총액 (옵션 포함)', 'food')
member=st.checkbox('현재 멤버십 회원')
st.header('2. 배달 방식')
st.caption('확인된 방식만 선택하세요. 0원은 실제 무료일 때만 입력합니다. 회원·비회원 조건을 각각 확인하세요.')
methods=[]
for n in METHODS:
    with st.expander(n,expanded=False):
        enabled=st.checkbox('이 방식 비교에 포함',key=n+'enabled')
        minimum=amount('최소 주문금액',n+'minimum'); regular=amount('비회원 배달비',n+'regular'); mem=amount('회원 배달비',n+'member')
        coupon=st.checkbox('이 방식에 일반 쿠폰 적용 가능',key=n+'coupon')
        if enabled and None not in (minimum,regular,mem): methods.append(Method(n,minimum,regular,mem,coupon))
        elif enabled: st.warning('누락된 금액을 입력해야 이 방식이 비교됩니다.')
st.header('3. 할인 및 추가 메뉴')
threshold=amount('일반 쿠폰 최소 적용 금액','threshold'); discount=amount('일반 쿠폰 할인액 (배달비 회원 할인 제외)','discount')
extras=[]
for i in range(3):
    with st.expander(f'추가 메뉴 후보 {i+1}'):
        name=st.text_input('메뉴명',key=f'extra_name{i}'); price=amount('가격',f'extra_price{i}',0)
        if name.strip() and price is not None and price>0: extras.append((name,price))
st.caption('후보 중 한 개만 추가하는 경우를 각각 비교합니다.')
st.header('4. 멤버십 경제성')
subscription=amount('월 구독료','subscription',3990)
count=st.number_input('월 예상 주문 횟수',min_value=0,max_value=1000,value=4)
confirmed=st.checkbox('선택한 방식의 최소 주문금액, 회원·비회원 배달비 및 쿠폰 조건을 확인했습니다.',key='confirm')
if st.button('최저가 계산',type='primary'):
    if not confirmed or subscription is None or not methods or food is None or food<=0 or threshold is None or discount is None or any(st.session_state.get(n+'enabled') and any(st.session_state.get(n+f) is None for f in ['minimum','regular','member']) for n in METHODS): st.warning('음식 금액과 비교할 방식 및 조건을 확인하세요.')
    else:
        regular=compare(food,extras,methods,threshold,discount,False); members=compare(food,extras,methods,threshold,discount,True); rows=members if member else regular
        if not rows: st.warning('최소 주문금액을 충족하는 주문이 없습니다.')
        else:
            st.metric('최저 결제 금액',won(rows[0]['결제 금액']))
            st.write('공동 최저가 포함:', ' / '.join(r['방식']+' · '+r['추가 메뉴'] for r in rows if r['결제 금액']==rows[0]['결제 금액']))
            st.dataframe(rows,hide_index=True,use_container_width=True)
            m=monthly(regular,members,count,subscription)
            if m:
                st.subheader('월 지출 비교'); a,b=st.columns(2); a.metric('미가입',won(m['미가입'])); b.metric('가입',won(m['가입']))
                st.metric('가입 시 월 절약액',won(m['절약'])); st.write('손익분기 주문 횟수:',m['손익분기'] if m['손익분기'] is not None else '없음')
                st.caption('같은 주문 조건 반복, 각 회원 상태별 최저가 기준. 음수 절약액은 가입이 더 비쌈을 의미합니다.')
st.caption('배민 공식 연동 서비스가 아닙니다. 실제 주문 전 앱의 최종 금액을 확인하세요.')
