# dashboard_election.py — 제9회 광역단체장 선거 결과 인터랙티브 대시보드
# 입력: data/clean/광역단체장_2026_정제.csv
# 실행: python3 -m streamlit run dashboard_election.py
# 비고: 외부 의존성 없이 streamlit 동봉 altair만 사용. 정당색 통일(민주 파랑 / 국힘 빨강).

import altair as alt
import pandas as pd
import streamlit as st

CSV = "data/clean/광역단체장_2026_정제.csv"
정당색 = {"더불어민주당": "#1565c0", "국민의힘": "#e53935", "무소속": "#6b6b6b"}

st.set_page_config(page_title="2026 광역단체장 선거 대시보드", page_icon="🗳️", layout="wide")


@st.cache_data
def 데이터로드():
    df = pd.read_csv(CSV, encoding="utf-8-sig")
    df["정당단축"] = df["정당그룹"].map({"더불어민주당": "민주", "국민의힘": "국힘", "무소속": "무소속"})
    return df


df = 데이터로드()
당선 = df[df["당락"] == "당선"].copy()

# ── 헤더 ───────────────────────────────────────────────────
st.title("🗳️ 제9회 전국동시지방선거 — 광역단체장")
st.caption("출처: 중앙선거관리위원회(info.nec.go.kr) 공식 파싱 · 선거일 2026.06.03 · 16개 광역 스냅샷")

# ── 사이드바 필터 ──────────────────────────────────────────
st.sidebar.header("필터")
정당선택 = st.sidebar.multiselect("정당", sorted(당선["정당그룹"].unique()),
                              default=sorted(당선["정당그룹"].unique()))
지역선택 = st.sidebar.multiselect("지역", sorted(당선["지역"].unique()),
                              default=sorted(당선["지역"].unique()))
st.sidebar.markdown("---")
st.sidebar.info("⚠️ **함정 주의**: 단일 선거 스냅샷이라 과거 회차 대비 '스윙'은 계산 불가. "
                "현직 낙선은 *결과*일 뿐 인과 단정 금지. 수집 표본은 당선+주요 2위만(득표율 합 ≠ 100%).")

당선_f = 당선[당선["정당그룹"].isin(정당선택) & 당선["지역"].isin(지역선택)]
if 당선_f.empty:
    st.warning("선택한 조건에 해당하는 당선자가 없습니다. 필터를 조정하세요.")
    st.stop()

# ── KPI ────────────────────────────────────────────────────
현직재출마 = df[df["현직단체장"] == True]
현직생존 = 현직재출마[현직재출마["당락"] == "당선"]
접전지 = 당선_f[당선_f["당선격차"] < 5]

c1, c2, c3, c4 = st.columns(4)
민주수 = (당선_f["정당그룹"] == "더불어민주당").sum()
국힘수 = (당선_f["정당그룹"] == "국민의힘").sum()
c1.metric("당선 (민주 / 국힘)", f"{민주수} / {국힘수}", help="필터 적용 결과")
c2.metric("현직 생존율", f"{len(현직생존)}/{len(현직재출마)}",
          f"{len(현직생존)/len(현직재출마)*100:.0f}% (전체 기준)")
c3.metric("접전지 (<5%p)", f"{len(접전지)}곳")
c4.metric("당선자 평균연령", f"{당선_f['나이'].mean():.1f}세")

st.markdown("---")

# ── 1·2행 차트 ─────────────────────────────────────────────
좌, 우 = st.columns(2)

with 좌:
    st.subheader("정당별 당선 분포")
    분포 = 당선_f["정당그룹"].value_counts().reset_index()
    분포.columns = ["정당그룹", "당선수"]
    차트 = (alt.Chart(분포).mark_bar()
            .encode(x=alt.X("당선수:Q", title="당선 광역 수"),
                    y=alt.Y("정당그룹:N", sort="-x", title=None),
                    color=alt.Color("정당그룹:N", scale=alt.Scale(domain=list(정당색), range=list(정당색.values())), legend=None),
                    tooltip=["정당그룹", "당선수"])
            .properties(height=180))
    st.altair_chart(차트, use_container_width=True)

with 우:
    st.subheader("당선자 연령대")
    연령 = 당선_f["연령대"].value_counts().reindex(["40대 이하", "50대", "60대", "70대 이상"]).fillna(0).reset_index()
    연령.columns = ["연령대", "당선수"]
    차트2 = (alt.Chart(연령).mark_bar(color="#444")
             .encode(x=alt.X("연령대:N", sort=["40대 이하", "50대", "60대", "70대 이상"], title=None),
                     y=alt.Y("당선수:Q", title="당선 수"),
                     tooltip=["연령대", "당선수"])
             .properties(height=180))
    st.altair_chart(차트2, use_container_width=True)

# ── 지역별 당선격차 (접전 강조) ────────────────────────────
st.subheader("지역별 당선격차 (1위 − 2위, %p)")
격차 = 당선_f.assign(접전=lambda x: x["당선격차"] < 5).copy()
차트3 = (alt.Chart(격차).mark_bar()
         .encode(x=alt.X("당선격차:Q", title="당선격차 (%p)"),
                 y=alt.Y("지역:N", sort="-x", title=None),
                 color=alt.Color("정당그룹:N", scale=alt.Scale(domain=list(정당색), range=list(정당색.values())),
                                 legend=alt.Legend(title="당선 정당", orient="top")),
                 opacity=alt.Opacity("접전:N", scale=alt.Scale(domain=[True, False], range=[1.0, 0.55]), legend=None),
                 tooltip=["지역", "검색명", "정당그룹", alt.Tooltip("당선격차:Q", format=".2f"),
                          alt.Tooltip("득표율:Q", format=".2f")])
         .properties(height=max(220, len(격차) * 24)))
st.altair_chart(차트3, use_container_width=True)
st.caption("진한 막대 = 접전지(격차 5%p 미만). 색 = 당선 정당.")

# ── 현직 프리미엄 ──────────────────────────────────────────
st.subheader("현직 광역단체장의 재선 결과")
현 = 현직재출마.assign(결과=lambda x: x["당락"]).copy()
차트4 = (alt.Chart(현).mark_circle(size=200, opacity=0.85)
         .encode(x=alt.X("득표율:Q", title="현직 후보 득표율 (%)"),
                 y=alt.Y("지역:N", sort="-x", title=None),
                 color=alt.Color("당락:N", scale=alt.Scale(domain=["당선", "낙선"], range=["#2e7d32", "#c62828"]),
                                 legend=alt.Legend(title="현직 결과", orient="top")),
                 tooltip=["지역", "검색명", "정당그룹", "당락", alt.Tooltip("득표율:Q", format=".2f")])
         .properties(height=max(220, len(현) * 26)))
st.altair_chart(차트4, use_container_width=True)
st.caption(f"재출마 현직 {len(현직재출마)}명 중 생존 {len(현직생존)}명({len(현직생존)/len(현직재출마)*100:.0f}%) — "
           f"생존자: {', '.join(현직생존['검색명'])} (전원 국민의힘).")

# ── 지역 상세: 1·2위 득표율 비교 ───────────────────────────
st.subheader("지역 상세 — 1·2위 득표율 비교")
지역하나 = st.selectbox("지역 선택", sorted(당선_f["지역"].unique()))
대결 = df[df["지역"] == 지역하나].sort_values("득표율", ascending=False)
차트5 = (alt.Chart(대결).mark_bar()
         .encode(x=alt.X("득표율:Q", title="득표율 (%)"),
                 y=alt.Y("검색명:N", sort="-x", title=None),
                 color=alt.Color("정당그룹:N", scale=alt.Scale(domain=list(정당색), range=list(정당색.values())),
                                 legend=None),
                 tooltip=["검색명", "정당그룹", alt.Tooltip("득표율:Q", format=".2f"),
                          alt.Tooltip("득표수:Q", format=",")])
         .properties(height=140))
st.altair_chart(차트5, use_container_width=True)

# ── 원자료 테이블 ──────────────────────────────────────────
with st.expander("당선자 전체 표 보기"):
    표 = 당선_f.sort_values("당선격차")[
        ["지역", "검색명", "정당그룹", "성별", "나이", "득표수", "득표율", "당선격차", "현직단체장"]
    ].rename(columns={"검색명": "당선인", "현직단체장": "현직재선"})
    st.dataframe(표, use_container_width=True, hide_index=True)

st.markdown("---")
st.caption("데이터팝콘 · data-analysis-pipeline 함정 체크리스트 적용 · 단일 파일 Streamlit 앱")
