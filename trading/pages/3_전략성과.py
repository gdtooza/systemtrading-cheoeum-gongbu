# Chapter 2 절 06 · Chapter 6 절 06 · Chapter 7 절 06 — 매매 통계를 화면으로
# 프롬프트: "pages/3_전략성과.py를 만들어줘. trade_log.csv로 월을 고르면 전략(매수조건)별
#           매매 횟수·승률·평균 수익률·손익비·총 수익금을 표로, 월별 누적 수익금을 선 그래프로 보여줘.
#           수수료·세금을 뺀 실질 수익도 같이."
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.graph_objects as go

from disclaimer import 빈_매매기록
from webutil import HERE, setup
from report_calc import by_group, monthly, summarize

FEE = 0.00015   # 매수·매도 수수료 0.015%
TAX = 0.0020    # 매도 시 증권거래세 0.20%

st = setup("전략 성과", "월간 리뷰도 화면으로. 매달 같은 프롬프트를 칠 필요가 없어진다.")
LOG = HERE / "trade_log.csv"
raw = pd.read_csv(LOG, dtype={"종목코드": str}) if LOG.exists() else pd.DataFrame()
if raw.empty:
    st.info(f"{빈_매매기록} 예시는 trade_log_example.csv에 있다.")
    st.stop()

raw["날짜"] = pd.to_datetime(raw["날짜"])
raw["월"] = raw["날짜"].dt.strftime("%Y-%m")
# 수수료·세금 차감 실질 수익금
raw["비용"] = (raw["매수가"] * raw["수량"] * FEE
             + raw["매도가"] * raw["수량"] * (FEE + TAX)).round(0)
raw["실질수익금"] = (raw["수익금"] - raw["비용"]).round(0)

월목록 = sorted(raw["월"].unique(), reverse=True)
c1, c2 = st.columns([1, 2])
고른월 = c1.selectbox("월 선택", ["전체"] + 월목록, index=1 if 월목록 else 0)
df = raw if 고른월 == "전체" else raw[raw["월"] == 고른월]
전략필터 = c2.multiselect("매수조건 필터", sorted(df["매수조건"].dropna().unique()))
if 전략필터:
    df = df[df["매수조건"].isin(전략필터)]
if df.empty:
    st.warning("이 조건에 맞는 매매가 없다.")
    st.stop()

s = summarize(df["수익률"])
m = st.columns(6)
m[0].metric("매매 수", s["매매수"])
m[1].metric("승률", f"{s['승률(%)']}%")
m[2].metric("손익비", f"{s['손익비']}배")
m[3].metric("총 수익금", f"{df['수익금'].sum():,.0f}원")
m[4].metric("실질 수익", f"{df['실질수익금'].sum():,.0f}원")
m[5].metric("비용(수수료·세)", f"{df['비용'].sum():,.0f}원")
st.caption(f"수수료 {FEE*100:.3f}% · 매도세 {TAX*100:.2f}% 반영. 실질 = 수익금 − 비용.")

st.subheader("전략별 성과")
표 = by_group(df, "매수조건")
표["평균수익률(%)"] = 표["매수조건"].map(df.groupby("매수조건")["수익률"].mean().round(2))
표["실질수익금"] = 표["매수조건"].map(df.groupby("매수조건")["실질수익금"].sum().round(0).astype(int))
표 = 표[["매수조건", "매매수", "승률(%)", "평균수익률(%)", "손익비", "총수익금", "실질수익금"]]
st.dataframe(
    표, hide_index=True, use_container_width=True,
    column_config={
        "승률(%)": st.column_config.NumberColumn("승률(%)", format="%.1f"),
        "손익비": st.column_config.NumberColumn("손익비", format="%.2f"),
        "평균수익률(%)": st.column_config.NumberColumn(format="%.2f"),
        "총수익금": st.column_config.NumberColumn(format="%d"),
        "실질수익금": st.column_config.NumberColumn(format="%d"),
    },
)

st.subheader("월별 누적 수익금")
월표 = monthly(raw.assign(날짜=raw["날짜"].dt.date))
if not 월표.empty:
    월표 = 월표.sort_values("월")
    월표["누적수익금"] = 월표["총수익금"].cumsum()
    # 실질 누적
    실질월 = raw.groupby("월")["실질수익금"].sum().reindex(월표["월"]).fillna(0)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=월표["월"], y=월표["누적수익금"], mode="lines+markers",
                             name="누적 수익금", line=dict(color="#03C75A", width=3)))
    fig.add_trace(go.Scatter(x=월표["월"], y=실질월.cumsum().values, mode="lines+markers",
                             name="누적 실질수익", line=dict(color="#3182F6", width=2, dash="dot")))
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=20, b=10),
                      yaxis_title="원", legend=dict(orientation="h", y=1.12))
    if 고른월 != "전체":
        fig.add_vline(x=고른월, line_dash="dash", line_color="#8B8F96")
    st.plotly_chart(fig, use_container_width=True)

t1, t2 = st.tabs(["매매 내역", "AI 분석 프롬프트"])
with t1:
    보여 = df.sort_values("날짜", ascending=False).copy()
    보여["날짜"] = 보여["날짜"].dt.strftime("%Y-%m-%d")
    st.dataframe(보여.drop(columns=["월"], errors="ignore"), hide_index=True, use_container_width=True)
    st.download_button("CSV 내려받기", 보여.to_csv(index=False).encode("utf-8-sig"),
                       "trade_log_filtered.csv", "text/csv")
with t2:
    프롬프트 = ("너는 전문 계좌 분석관이야. 아래 첨부한 나의 매매 로그(엑셀/CSV) 데이터를 분석해서 다음 항목이 포함된 성과 리포트를 작성해 줘.\n"
             "1. 기본 지표: 전체 매매 횟수, 승률(%), 평균 익절 및 평균 손절 수익률(%), 손익비, 기대값\n"
             "2. 심층 분석: 전략별 성과 비교, 투입금액(등급)별 성과, 요일 및 시간대별 특징 분석\n"
             "3. 개선 제안: 내 매매 패턴의 치부나 문제점을 짚어내고, 계좌 우상향을 위한 구체적인 행동 지침 3가지 제시\n\n"
             "[나의 매매 로그 데이터]\n" + df.to_csv(index=False))
    st.code(프롬프트, language=None)
    st.caption("오른쪽 위 복사 버튼을 누르면 선택한 월·조건의 매매 기록까지 한 번에 복사된다.")
