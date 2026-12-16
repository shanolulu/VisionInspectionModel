import numpy as np
import pandas as pd
import streamlit as st

# ------------------------------------------------------------
# 기본 설정
# ------------------------------------------------------------
st.set_page_config(page_title="제조 품질 현황 대시보드", layout="wide")

REQUIRED_COLUMNS = ["inspection_date", "product_id", "result", "defect_type", "confidence"]


# ------------------------------------------------------------
# 1. 샘플 데이터 생성 (CSV를 올리지 않았을 때 사용)
# ------------------------------------------------------------
@st.cache_data
def make_sample_data(n_rows=300):
    rng = np.random.default_rng(42)  # 매번 같은 데이터가 나오도록 고정

    dates = pd.date_range("2026-10-01", "2026-10-31", freq="D")
    products = ["P001", "P002", "P003", "P004", "P005"]
    defect_types = ["Scratch", "Crack", "Stain", "Dent"]

    rows = []
    for _ in range(n_rows):
        result = rng.choice(["OK", "NG"], p=[0.9, 0.1])
        if result == "OK":
            defect_type = "None"
            confidence = rng.uniform(0.90, 0.99)
        else:
            defect_type = rng.choice(defect_types)
            confidence = rng.uniform(0.75, 0.95)

        rows.append(
            {
                "inspection_date": rng.choice(dates),
                "product_id": rng.choice(products),
                "result": result,
                "defect_type": defect_type,
                "confidence": round(confidence, 2),
            }
        )

    df = pd.DataFrame(rows)
    return df.sort_values("inspection_date").reset_index(drop=True)


# ------------------------------------------------------------
# 2. 데이터 정리 (형식 통일)
# ------------------------------------------------------------
def clean_data(df):
    df = df.copy()
    df["inspection_date"] = pd.to_datetime(df["inspection_date"], errors="coerce")
    df = df.dropna(subset=["inspection_date"])  # 날짜를 읽지 못한 행은 제외

    df["product_id"] = df["product_id"].astype(str).str.strip()
    df["result"] = df["result"].astype(str).str.strip().str.upper()
    # pandas는 CSV의 "None" 글자를 빈 값으로 읽으므로 다시 "None"으로 채운다
    df["defect_type"] = df["defect_type"].fillna("None").astype(str).str.strip()
    df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")
    return df


# ------------------------------------------------------------
# 3. 사이드바 - CSV 업로드
# ------------------------------------------------------------
st.sidebar.header("데이터")
uploaded_file = st.sidebar.file_uploader("CSV 파일 업로드", type=["csv"])

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
    except UnicodeDecodeError:
        # 한글 Windows 엑셀에서 저장한 CSV(cp949)도 읽을 수 있게 처리
        uploaded_file.seek(0)
        raw_df = pd.read_csv(uploaded_file, encoding="cp949")
    missing = [col for col in REQUIRED_COLUMNS if col not in raw_df.columns]
    if missing:
        st.error(f"CSV에 필요한 컬럼이 없습니다: {', '.join(missing)}")
        st.stop()
    st.sidebar.success("업로드한 CSV를 사용 중입니다.")
else:
    raw_df = make_sample_data()
    st.sidebar.info("CSV가 없어서 샘플 데이터를 사용 중입니다.")

df = clean_data(raw_df)

if df.empty:
    st.error("사용할 수 있는 데이터가 없습니다. CSV 내용을 확인해 주세요.")
    st.stop()

# ------------------------------------------------------------
# 4. 사이드바 - 필터
# ------------------------------------------------------------
st.sidebar.header("필터")

min_date = df["inspection_date"].min().date()
max_date = df["inspection_date"].max().date()
date_range = st.sidebar.date_input(
    "검사 날짜",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
# 날짜를 하나만 고른 상태(선택 중)도 처리
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, (list, tuple)) and len(date_range) == 1:
    start_date = end_date = date_range[0]
else:
    start_date = end_date = date_range

product_options = sorted(df["product_id"].unique())
selected_products = st.sidebar.multiselect("제품", product_options, default=product_options)

result_options = ["OK", "NG"]
selected_results = st.sidebar.multiselect("검사 결과", result_options, default=result_options)

filtered = df[
    (df["inspection_date"].dt.date >= start_date)
    & (df["inspection_date"].dt.date <= end_date)
    & (df["product_id"].isin(selected_products))
    & (df["result"].isin(selected_results))
]

# ------------------------------------------------------------
# 5. 제목
# ------------------------------------------------------------
st.title("제조 품질 현황 대시보드")
st.caption("AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링")

if filtered.empty:
    st.warning("선택한 조건에 맞는 데이터가 없습니다. 필터를 조정해 주세요.")
    st.stop()

# ------------------------------------------------------------
# 6. 상단 KPI 카드
# ------------------------------------------------------------
total_count = len(filtered)
ok_count = int((filtered["result"] == "OK").sum())
ng_count = int((filtered["result"] == "NG").sum())
defect_rate = ng_count / total_count * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("전체 검사", f"{total_count:,} 건")
col2.metric("정상 (OK)", f"{ok_count:,} 건")
col3.metric("불량 (NG)", f"{ng_count:,} 건")
col4.metric("불량률", f"{defect_rate:.1f} %")

st.divider()

# ------------------------------------------------------------
# 7. 중단 그래프
# ------------------------------------------------------------
left, right = st.columns(2)

with left:
    st.subheader("날짜별 검사 현황")
    daily = (
        filtered.groupby(filtered["inspection_date"].dt.date)
        .agg(검사건수=("result", "size"), 불량건수=("result", lambda s: (s == "NG").sum()))
    )
    daily.index.name = "날짜"
    st.line_chart(daily)

with right:
    st.subheader("불량 유형별 건수")
    ng_data = filtered[filtered["result"] == "NG"]
    if ng_data.empty:
        st.info("선택한 조건에 불량 데이터가 없습니다.")
    else:
        defect_counts = ng_data["defect_type"].value_counts()
        defect_counts.index.name = "불량 유형"
        defect_counts.name = "건수"
        st.bar_chart(defect_counts)

st.divider()

# ------------------------------------------------------------
# 8. 하단 - 최근 검사 결과 10건 (OK/NG 색 구분)
# ------------------------------------------------------------
def color_result(value):
    if value == "OK":
        return "background-color: #d4edda; color: #155724;"
    if value == "NG":
        return "background-color: #f8d7da; color: #721c24;"
    return ""


st.subheader("최근 검사 결과 10건")
recent = filtered.sort_values("inspection_date", ascending=False).head(10).copy()
recent["inspection_date"] = recent["inspection_date"].dt.strftime("%Y-%m-%d")
st.dataframe(
    recent.style.map(color_result, subset=["result"]).format({"confidence": "{:.2f}"}),
    hide_index=True,
    width="stretch",
)

with st.expander("원본 데이터 미리보기 (앞 20행)"):
    st.dataframe(raw_df.head(20), width="stretch")
