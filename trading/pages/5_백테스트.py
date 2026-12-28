# Chapter 5 절 06 · Chapter 7 사례 ② · Chapter 8 절 04~05 — 백테스트를 화면에서
# 프롬프트: "pages/5_백테스트.py를 만들어줘. 종목, 기간, 이동평균 기간, 매수 시점(신호 다음 날 시가 / 신호일 종가)을 고르고
#           '실행' 버튼을 누르면 앞에서 만든 백테스트를 돌려줘. 결과로 승률·평균수익·평균손실·누적수익률·MDD를
#           숫자판으로 크게 보여주고, 아래에 누적 수익 곡선을 그려줘."
#  - 이평선 돌파 백테스트 (이평 기간·매수 시점·수수료/거래세 선택)
#  - In-Sample/Out-of-Sample 나눠 보기, 7일선 vs 15일선 지지선 비교
# 계산 코드는 ch05_python_basics/backtest_ma5.py, ch07_strategies/ma_support_backtest.py를 그대로 쓴다.
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
import pandas as pd
import plotly.graph_objects as go

import theme
from webutil import CH05, CH08, HERE, need, setup

st = setup("백테스트", "백테스트는 출발점이지 보증서가 아니다. 양(+)이면 그제야 관찰 → 수동 → 모의투자로 넘어간다.")
if not (need(CH05, "Chapter 5 백테스트 코드가 필요하다.") and need(CH08, "Chapter 7 코드가 필요하다.")):
    st.stop()
import backtest_ma5 as bt          # noqa: E402
import ma_support_backtest as ms   # noqa: E402

다음날시가, 신호일종가 = "신호 다음 날 시가", "신호일 종가"


@st.cache_data(ttl=3600)
def data(code, period=None, start=None, end=None):
    """6자리 숫자 코드면 코스피(.KS) → 코스닥(.KQ) 순서로 찾아본다."""
    for t in ([code + ".KS", code + ".KQ"] if code.isdigit() else [code]):
        try:
            df = bt.get_data(t, period or "3y", start=start, end=end)
        except Exception:
            continue
        if not df.empty:
            df.attrs["ticker"] = t
            return df
    return pd.DataFrame()


def 돌파_백테스트(df: pd.DataFrame, n: int, 매수시점: str, fee: float, tax: float) -> pd.DataFrame:
    """backtest_ma5.run_backtest와 같은 규칙에 이평 기간·매수 시점만 고를 수 있게 한 것.
    신호: 종가가 n일선을 아래→위로 뚫은 날. 매도: 신호 다음 날 종가(두 방식 모두 같은 날 판다)."""
    c = df["Close"]
    ma = c.rolling(n).mean()
    돌파 = (c.shift(1) <= ma.shift(1)) & (c > ma)
    idx = list(df.index)
    trades = []
    for i in range(len(idx) - 1):
        if not 돌파.iloc[i]:
            continue
        신호일, 다음날 = idx[i], idx[i + 1]
        if 매수시점 == 다음날시가:
            매수일, 매수가 = 다음날, float(df.loc[다음날, "Open"])
        else:
            매수일, 매수가 = 신호일, float(df.loc[신호일, "Close"])
        매도가 = float(df.loc[다음날, "Close"])
        수익률 = (매도가 * (1 - fee - tax) - 매수가 * (1 + fee)) / (매수가 * (1 + fee)) * 100
        trades.append({"매수일": 매수일.strftime("%Y-%m-%d"), "매도일": 다음날.strftime("%Y-%m-%d"),
                       "매수가": 매수가, "매도가": 매도가, "수익률(%)": 수익률})
    return pd.DataFrame(trades)


try:
    wl = pd.read_csv(HERE / "watchlist.csv", dtype={"종목코드": str})
    이름 = dict(zip(wl["종목코드"], wl["종목명"]))
except (FileNotFoundError, KeyError):
    이름 = {}
직접 = "직접 입력"
c1, c2 = st.columns([2, 1])
고른 = c1.selectbox("종목", [*이름, 직접], format_func=lambda c: f"{이름[c]} ({c})" if c in 이름 else c)
if 고른 == 직접:
    code = c2.text_input("티커", placeholder="예: 005930", help="국내는 005930(6자리) 또는 035720.KQ, 미국은 AAPL").strip()
else:
    code = 고른
종목명 = 이름.get(code, code)
종목없음 = not code
if 종목없음:
    st.caption("종목을 넣으면 실행 버튼이 살아난다.")
st.caption("과거 성과는 미래 수익을 보장하지 않는다.")

t1, t2, t3 = st.tabs(["이평선 돌파", "In-Sample / Out-of-Sample", "7일선 vs 15일선"])

with t1:
    c1, c2, c3, c4 = st.columns(4)
    기간 = c1.selectbox("기간", ["1y", "3y", "5y", "10y"], index=1,
                       format_func=lambda p: {"1y": "1년", "3y": "3년", "5y": "5년", "10y": "10년"}[p])
    n = int(c2.number_input("이동평균 기간(일)", min_value=2, max_value=120, value=5, step=1))
    매수시점 = c3.radio("매수 시점", [다음날시가, 신호일종가], horizontal=True)
    비용 = c4.toggle("수수료 0.015% · 거래세 0.20% 반영", value=True)
    st.caption(f"규칙: 종가가 {n}일선을 위로 뚫으면 {'다음 날 시가에' if 매수시점 == 다음날시가 else '그날 종가에'} 사고, "
               "신호 다음 날 종가에 판다.")
    if 매수시점 == 신호일종가:
        st.caption("신호일 종가 매수는 장 마감 직전에 신호를 미리 보고 산다는 가정이다. 실제로는 그 가격에 못 살 수 있어 결과가 실제보다 높게 나오기 쉽다.")

    실행 = st.button("실행", type="primary", key="b1", disabled=종목없음)
    df = data(code, 기간) if 실행 else pd.DataFrame()
    t = 돌파_백테스트(df, n, 매수시점, bt.FEE if 비용 else 0, bt.TAX if 비용 else 0) if not df.empty else pd.DataFrame()
    if 실행 and df.empty:
        st.error(f"{code} 데이터를 못 받았다. 티커를 확인하거나 잠시 뒤 다시 해보자.")
    elif 실행 and t.empty:
        st.warning("매매가 한 번도 안 나왔다. 기간을 늘리거나 이동평균 기간을 바꿔보자.")
    elif 실행:
        s = bt.summarize(t)
        m = st.columns(5)
        m[0].metric("승률", f"{s['승률(%)']:.1f}%")
        m[1].metric("평균수익", f"{s['평균수익(%)']:+.2f}%")
        m[2].metric("평균손실", f"{s['평균손실(%)']:+.2f}%")
        m[3].metric("누적수익률", f"{s['누적수익률(%)']:+.1f}%")
        m[4].metric("MDD", f"{s['MDD(%)']:.1f}%")
        st.caption(f"{종목명} · {df.attrs.get('ticker', code)} · {df.index[0]:%Y-%m-%d} ~ {df.index[-1]:%Y-%m-%d} · "
                   f"매매 {s['매매수']}번 · 기대값 {s['기대값(%)']:+.3f}% · 매매마다 전액 투입해 복리로 굴렸다고 가정")

        theme.소제목("누적 수익 곡선", "매도일 기준")
        x = pd.to_datetime(t["매도일"])
        curve = ((1 + t["수익률(%)"] / 100).cumprod() - 1) * 100
        fig = go.Figure(go.Scatter(x=x, y=curve, mode="lines", name="누적 수익률(%)",
                                   line=dict(color=theme.GREEN, width=2),
                                   fill="tozeroy", fillcolor="rgba(3,199,90,0.08)"))
        fig.add_hline(y=0, line=dict(color=theme.GRAY, width=1, dash="dot"))
        fig.update_yaxes(ticksuffix="%")
        fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), hovermode="x unified", showlegend=False)
        st.plotly_chart(fig)
        with st.expander(f"매매 기록 {len(t)}건 보기"):
            st.dataframe(t.round(2), hide_index=True, use_container_width=True)

with t2:
    st.caption(r"2020\~2023년(In-Sample)에서 기대값이 높게 나오고 2024\~2025년(Out-of-Sample)에서 무너지면 과최적화를 의심한다. 비용 반영.")
    if st.button("나눠서 돌려보기", key="b2", disabled=종목없음):
        df = data(code, start="2019-11-01", end="2026-01-01")
        t = bt.run_backtest(df, bt.FEE, bt.TAX) if not df.empty else pd.DataFrame()
        if t.empty:
            st.warning("데이터가 없거나 매매가 한 번도 안 나왔다.")
        else:
            t["매수일"] = pd.to_datetime(t["매수일"])
            구간 = {"In-Sample (2020~2023)": ("2020-01-01", "2023-12-31"), "Out-of-Sample (2024~2025)": ("2024-01-01", "2025-12-31")}
            st.dataframe(pd.DataFrame({k: bt.summarize(t[(t["매수일"] >= a) & (t["매수일"] <= b)]) for k, (a, b) in 구간.items()}).T,
                         use_container_width=True)

with t3:
    c1, c2, c3, c4 = st.columns(4)
    ms.부근 = c1.number_input("부근(델타) %", value=1.0, step=0.5) / 100
    ms.익절 = c2.number_input("익절 %", value=4.0, step=0.5) / 100
    ms.손절 = c3.number_input("손절 %", value=5.0, step=0.5) / 100
    ms.보유기간 = int(c4.number_input("보유기간(일)", value=5, step=1))
    st.caption("저가가 이평선(전날까지) × (1+부근) 아래로 처음 내려온 날 그 가격에 산다. 같은 날 익절·손절 둘 다 닿으면 손절로 친다.")
    if st.button("비교하기", key="b3", disabled=종목없음):
        df = data(code, "3y")
        if df.empty:
            st.error(f"{code} 데이터를 못 받았다.")
        else:
            결과 = {f"{n}일선": ms.요약(ms.backtest_line(df, n)) for n in (7, 15)}
            st.dataframe(pd.DataFrame(결과).T, use_container_width=True)
            높은쪽 = max(결과, key=lambda k: 결과[k].get("기대값(%)", -999))
            st.info(f"{종목명}은 이 기간에는 {높은쪽}의 기대값이 더 높게 나왔다. 매매 수(표본)도 같이 보자. "
                    "과거 성과는 미래 수익을 보장하지 않는다.")
