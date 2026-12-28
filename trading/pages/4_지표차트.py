# Chapter 5 절 03·04 — 지표와 if문 신호를 차트로
# 프롬프트: "pages/4_지표차트.py를 만들어줘. watchlist.csv의 종목을 고르는 선택 상자를 두고, 고른 종목의 최근 6개월 일봉을 캔들 차트로 그려줘.
#           5일·20일 이동평균선, 엔벨롭(20일, 6%), 볼린저밴드(20일, 2배)는 체크박스로 켜고 끄게. yfinance 써줘."
# 관심종목을 고르면 그 종목의 매수 기준선을 엔진과 같은 함수(strategy_pullback.py의 매수_기준선)로 계산해 한 줄로 그린다.
# 아래 '오늘의 신호'는 '20일 고가 돌파', '매수 기준선 부근' 같은 신호를 바로 판정한다.
# 데이터: 야후 파이낸스(yfinance). 계좌가 없어도 된다.
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
import pandas as pd
import plotly.graph_objects as go

import config
import theme
from disclaimer import 빈_관심종목
from strategy_pullback import load_watchlist, should_buy, 기준_이름, 기준_칸, 매수_기준선, 빈칸, 새종목, 엔벨롭하단
from webutil import setup

ENV_DAYS, ENV_PCT = 20, 0.06   # 엔벨롭: 20일선 ±6% (책의 예시). '엔벨롭 하단' 종목은 그 종목의 기간·폭으로 그린다
BB_K = 2.0          # 볼린저밴드: 20일선 ± 표준편차 2배

st = setup("지표 차트", "지표는 전부 산수다. 원리를 알고 화면으로 확인한다. (Chapter 5)")


@st.cache_data(ttl=600)
def load(code: str, period: str) -> pd.DataFrame:
    import yfinance as yf
    for t in ([code] if "." in code else [code + ".KS", code + ".KQ"]):
        df = yf.download(t, period=period, progress=False, auto_adjust=False)
        if not df.empty:
            df.columns = df.columns.get_level_values(0)
            df.attrs["ticker"] = t
            return df
    return pd.DataFrame()


wl = load_watchlist()
이름 = dict(zip(wl["종목코드"], wl["종목명"]))
직접 = "직접 입력"
if wl.empty:
    st.info(f"{빈_관심종목} 아래에 종목코드를 직접 넣어도 된다.")
    st.page_link("pages/관심종목.py", label="관심종목으로 이동")
s1, s2 = st.columns([2, 1])
고른 = s1.selectbox("종목", [*이름, 직접], format_func=lambda c: f"{이름[c]} ({c})" if c in 이름 else c)
if 고른 == 직접:
    code = s2.text_input("종목코드", placeholder="예: 005930", help="국내는 6자리, 미국은 AAPL처럼 티커").strip()
else:
    code = 고른
if not code:
    st.caption("종목코드를 넣으면 차트를 그린다.")
    st.stop()

내것 = wl[wl["종목코드"] == code]
기준 = 내것.iloc[0].to_dict() if len(내것) else dict(새종목)     # 직접 입력한 종목은 매수 기준선을 그리지 않는다
if 기준["매수기준"] == 엔벨롭하단 and pd.notna(기준["기간"]) and pd.notna(기준["엔벨롭폭"]):
    ENV_DAYS, ENV_PCT = int(기준["기간"]), 기준["엔벨롭폭"] / 100

c1, c2, c3, c4 = st.columns(4)
보기_ma5 = c1.checkbox("5일 이동평균선", value=True)
보기_ma20 = c2.checkbox("20일 이동평균선", value=True)
보기_env = c3.checkbox(f"엔벨롭 ({ENV_DAYS}일, {ENV_PCT * 100:g}%)")
보기_bb = c4.checkbox(f"볼린저밴드 (20일, {BB_K:g}배)")

df = load(code, "2y")               # 긴 이평선도 계산하게 넉넉히 받고, 그림은 최근 6개월만 그린다
if df.empty:
    st.error("데이터를 못 받았다. 잠시 뒤 다시 해보자.")
    st.stop()

c = df["Close"]
ind = pd.DataFrame({"종가": c, "5일선": c.rolling(5).mean(), "20일선": c.rolling(20).mean()})
env = c.rolling(ENV_DAYS).mean()
ind["엔벨롭상단"], ind["엔벨롭하단"] = env * (1 + ENV_PCT), env * (1 - ENV_PCT)
sd = c.rolling(20).std()
ind["BB상단"], ind["BB하단"] = ind["20일선"] + BB_K * sd, ind["20일선"] - BB_K * sd

기준선 = 매수_기준선(기준, pd.DataFrame({"date": pd.to_datetime(df.index), "close": c.to_numpy()}).dropna())
전체, 전체지표 = df, ind
최근 = df.index >= df.index[-1] - pd.DateOffset(months=6)
df, c, ind = df[최근], c[최근], ind[최근]

fig = go.Figure(go.Candlestick(
    x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=c, name="일봉",
    increasing=dict(line=dict(color=theme.UP), fillcolor=theme.UP),
    decreasing=dict(line=dict(color=theme.DOWN), fillcolor=theme.DOWN)))
선 = []
if 보기_ma5:
    선.append(("5일선", "#F5A623", "solid"))
if 보기_ma20:
    선.append(("20일선", "#7B61FF", "solid"))
if 보기_env:
    선 += [("엔벨롭상단", "#03C75A", "dash"), ("엔벨롭하단", "#03C75A", "dash")]
if 보기_bb:
    선 += [("BB상단", "#8B8F96", "dot"), ("BB하단", "#8B8F96", "dot")]
for 열, 색, 모양 in 선:
    fig.add_trace(go.Scatter(x=ind.index, y=ind[열], name=열, mode="lines", line=dict(color=색, width=1.4, dash=모양)))
if 기준선:
    fig.add_hline(y=기준선, line=dict(color="#E8590C", width=1.6, dash="dash"),
                  annotation_text=f"매수 기준선 · {기준_이름(기준)} {기준선:,.0f}", annotation_position="top left")
휴장일 = pd.date_range(df.index[0], df.index[-1]).difference(df.index)
월초 = df.index.to_series().groupby(df.index.to_period("M")).first()     # 휴장일을 빼면 자동 눈금이 엉켜서 직접 찍는다
fig.update_xaxes(rangeslider_visible=False, rangebreaks=[dict(values=휴장일)],
                 tickvals=월초, ticktext=[f"{d:%Y-%m}" for d in 월초])
fig.update_yaxes(tickformat=",")
fig.update_layout(height=520, margin=dict(l=10, r=10, t=30, b=10),
                  legend=dict(orientation="h", y=1.06, x=0), hovermode="x unified")
st.plotly_chart(fig)
못그린_이유 = "일봉 부족"
if 내것.empty:
    못그린_이유 = "관심종목에 넣고 숫자를 채우면 계산한다"
    st.caption("직접 입력한 종목은 매수 기준선을 그리지 않는다. 관심종목에 넣고 숫자를 채우면 그린다.")
    st.page_link("pages/관심종목.py", label="관심종목으로 이동")
elif 모자람 := 빈칸(기준, 기준_칸):
    못그린_이유 = f"{', '.join(모자람)} 빈칸"
    st.warning(f"매수 기준선을 계산하려면 관심종목에서 {', '.join(모자람)}을(를) 넣어야 한다.")
    st.page_link("pages/관심종목.py", label="관심종목으로 이동")
elif 기준선 is None:
    st.warning(f"{기준_이름(기준)}을(를) 계산할 만큼 일봉이 없다. 엔진도 이 종목의 매수 조건은 보지 않는다.")

# 신호 (Chapter 5 절 03)
st.subheader("오늘의 신호")
df, c, ind = 전체, 전체["Close"], 전체지표
현재가 = float(c.iloc[-1])
고가20 = float(df["High"].iloc[-21:-1].max())
ma5, ma20 = ind["5일선"], ind["20일선"]
골든 = ma5.iloc[-2] <= ma20.iloc[-2] and ma5.iloc[-1] > ma20.iloc[-1]
rows = [
    ("20일 고가 돌파", 현재가 > 고가20, f"현재가 {현재가:,.0f} / 직전 20일 고가 {고가20:,.0f}"),
    ("매수 기준선 부근이거나 아래" + (f" · {기준_이름(기준)}" if 기준선 else ""), bool(기준선 and should_buy(현재가, 기준선)),
     f"현재가 {현재가:,.0f} / 기준선 {기준선:,.0f} (기준선보다 {config.MA_TOUCH_BAND:.0%} 위까지 닿은 것으로 본다)" if 기준선 else 못그린_이유),
    ("5일선이 20일선 위로 돌파", bool(골든), f"5일선 {ma5.iloc[-1]:,.0f} / 20일선 {ma20.iloc[-1]:,.0f}"),
    (f"엔벨롭 하단({ENV_DAYS}일, {ENV_PCT * 100:g}%) 아래", 현재가 <= ind['엔벨롭하단'].iloc[-1], f"엔벨롭 하단 {ind['엔벨롭하단'].iloc[-1]:,.0f}"),
    ("볼린저 하단 아래", 현재가 <= ind["BB하단"].iloc[-1], f"BB 하단 {ind['BB하단'].iloc[-1]:,.0f}"),
]
st.dataframe(pd.DataFrame([{"신호": a, "지금": "✅ 신호" if b else "—", "근거": d} for a, b, d in rows]),
             hide_index=True)
st.caption(f"{df.attrs.get('ticker')} · 마지막 봉 {df.index[-1]:%Y-%m-%d}. 야후 파이낸스 종가라 증권사 시세로 계산하는 매수 타점과 조금 다를 수 있다. 추천이 아니다.")
with st.expander("지표 표 보기"):
    st.dataframe(ind.tail(30).round(0))
