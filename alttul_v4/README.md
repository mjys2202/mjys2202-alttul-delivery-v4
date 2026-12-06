# 알뜰배달단 V4
무료 API 없는 주문 비교 앱. Python 3.12 권장. GitHub 저장소 최상위에 이 폴더의 **내용물**을 업로드하세요 (packages.txt 포함). Streamlit Community Cloud에서 main / app.py 선택. Secrets 불필요. packages.txt는 시스템 OCR 엔진 및 한국어 모델 설치용입니다.

직접 입력 또는 OCR 사진 분석 또는 ChatGPT 결과 가져오기 선택. OCR은 서버에서 실행하며 외부 AI API를 호출하지 않습니다. OCR 원문과 후보 금액을 확인한 뒤 반영하고 미확인 조건은 직접 입력하세요. ChatGPT는 별도 웹사이트에서 사진과 제공 프롬프트를 입력하고 JSON 응답을 붙여넣습니다. ChatGPT 자체 사용량 제한은 적용됩니다. 사진의 개인정보는 가리세요.

최소 주문금액, 회원/비회원 배달비, 일반 쿠폰 적용 방식 및 금액을 확인합니다. 쿠폰이 없다면 최소 적용금액과 할인액에 0 입력. 실제 무료인 경우에만 배달비 0 입력. 추가 메뉴는 후보 중 한 개씩 비교합니다. 동일 주문 반복을 가정하여 회원별 최저가와 월 구독료를 비교합니다. 실시간 배민 연동, 복수 쿠폰, 배달 방식별 메뉴 가격 차이는 지원하지 않습니다. OCR은 취소선 및 회원 여부를 확정하지 않으므로 배달비 자동 입력을 하지 않습니다.

로컬 실행: Tesseract 및 kor/eng 언어팩을 OS에 설치하고 `pip install -r requirements.txt`, `streamlit run app.py`. 테스트: `python -m unittest discover -v`. 로고는 기존 팀 로고(ChatGPT 이미지 생성) 재사용.
