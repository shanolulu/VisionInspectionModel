# 제조 품질 현황 대시보드

AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링용 Streamlit 대시보드입니다.

## 기능

- CSV 업로드 (업로드하지 않으면 코드에서 샘플 데이터 300건 자동 생성)
- KPI 카드: 전체 검사 / 정상 / 불량 / 불량률
- 날짜별 검사·불량 건수 선그래프
- 불량 유형별 건수 막대그래프
- 최근 검사 결과 10건 표 (OK는 초록, NG는 빨강으로 표시)
- 사이드바 필터: 날짜, 제품, 검사 결과

## 파일 구조

```
quality-dashboard/
├─ app.py              # 대시보드 코드 전체
├─ requirements.txt    # 필요한 패키지 목록
├─ README.md           # 이 문서
└─ sample_data.csv     # 업로드 테스트용 예시 CSV
```

## CSV 형식

첫 줄에 아래 5개 컬럼이 있어야 합니다.

| 컬럼 | 설명 | 예시 |
|---|---|---|
| inspection_date | 검사 날짜 | 2026-10-01 |
| product_id | 제품 ID | P001 |
| result | 검사 결과 (OK / NG) | NG |
| defect_type | 불량 유형 (정상은 None) | Scratch |
| confidence | 판정 신뢰도 (0~1) | 0.91 |

```csv
inspection_date,product_id,result,defect_type,confidence
2026-10-01,P001,OK,None,0.98
2026-10-01,P002,NG,Scratch,0.91
```

## 로컬 실행 방법 (Windows 11 + VS Code)

1. [python.org](https://www.python.org/)에서 Python 3.11 또는 3.12를 설치합니다. 설치할 때 **"Add python.exe to PATH"** 를 체크합니다.
2. VS Code에서 프로젝트 폴더를 열고 터미널을 엽니다 (메뉴 `Terminal > New Terminal`).
3. 가상환경을 만들고 활성화합니다.
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
   PowerShell에서 "스크립트를 실행할 수 없습니다" 오류가 나면 아래 명령을 한 번 실행한 뒤 다시 활성화합니다.
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
4. 패키지를 설치합니다.
   ```powershell
   pip install -r requirements.txt
   ```
5. 앱을 실행합니다.
   ```powershell
   streamlit run app.py
   ```
   브라우저가 자동으로 열립니다. 열리지 않으면 `http://localhost:8501` 로 접속합니다.
6. 종료할 때는 터미널에서 `Ctrl + C` 를 누릅니다.

## GitHub에 올리기

1. GitHub에서 새 저장소(repository)를 만듭니다. 예: `quality-dashboard` (Public 권장)
2. 프로젝트 폴더에 `.gitignore` 파일을 만들고 다음 내용을 넣습니다. 가상환경 폴더가 올라가지 않게 하기 위함입니다.
   ```
   .venv/
   __pycache__/
   ```
3. VS Code 터미널에서 실행합니다. (`<사용자명>` 부분은 본인 계정으로 바꿉니다.)
   ```powershell
   git init
   git add .
   git commit -m "first commit"
   git branch -M main
   git remote add origin https://github.com/<사용자명>/quality-dashboard.git
   git push -u origin main
   ```
   처음 push할 때 GitHub 로그인 창이 뜨면 로그인합니다.

## Streamlit Community Cloud 배포

1. [share.streamlit.io](https://share.streamlit.io/)에 GitHub 계정으로 로그인합니다.
2. **Create app** (또는 New app)을 누릅니다.
3. 다음과 같이 입력합니다.
   - Repository: `<사용자명>/quality-dashboard`
   - Branch: `main`
   - Main file path: `app.py`
4. Advanced settings에서 Python 버전을 3.11 또는 3.12로 선택합니다 (선택 사항).
5. **Deploy** 를 누르면 몇 분 뒤 `https://<앱이름>.streamlit.app` 주소로 접속할 수 있습니다.
6. 이후 GitHub에 코드를 push하면 앱이 자동으로 다시 배포됩니다.

> 참고: 버튼 이름 등 Cloud 화면 구성은 바뀔 수 있습니다.

## 자주 발생하는 문제

| 증상 | 해결 |
|---|---|
| `streamlit` 명령을 찾을 수 없음 | 가상환경 활성화 여부 확인, 또는 `python -m streamlit run app.py` |
| "필요한 컬럼이 없습니다" | CSV 첫 줄 컬럼명이 위 표와 정확히 같은지 확인 |
| 한글 CSV가 깨짐 | UTF-8과 cp949(엑셀 기본)는 자동 처리됨. 그래도 깨지면 엑셀에서 "CSV UTF-8" 형식으로 저장 |
| Cloud 배포 시 모듈 오류 | `requirements.txt`가 저장소 최상위에 있는지 확인 |
