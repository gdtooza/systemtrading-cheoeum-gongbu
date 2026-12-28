# Chapter 6 절 03 — 관심종목 시세판
# 프롬프트: "pages/시세.py를 만들어줘. watchlist.csv 종목의 현재가를 get_current_price로 받아 표로 보여주고,
#           10초마다 저절로 새로고침되게. 7일선보다 아래에 있는 종목은 행을 노란색으로 칠해줘."
# 지금은 7일선 대신 종목마다 관심종목에 적은 매수기준(20일선, 엔벨롭 하단 등)과 비교한다.
# 기준선은 엔진(strategy_pullback.py)의 매수_기준선()으로 계산하고, 매수 조건에 닿은 줄을 노랗게 칠한다.
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
from datetime import datetime

import pandas as pd

import config
import theme
from disclaimer import 빈_관심종목
from strategy_pullback import load_watchlist, should_buy, 기준_이름, 기준_칸, 매수_기준선, 빈칸, 빈칸_안내, 필요한_일수
from webutil import setup

노랑 = "#FFF3BF"

st = setup("시세", "관심종목 현재가를 10초마다 다시 받는다. 매수 기준선 가까이 내려온 종목은 노란 줄로 표시한다.")


@st.cache_data(show_spinner=False)
def _기준선(종목코드: str, 매수기준: str, 기간: float, 엔벨롭폭: float, 언제: str) -> float:
    from get_price import get_daily
    row = {"매수기준": 매수기준, "기간": 기간, "엔벨롭폭": 엔벨롭폭}
    값 = 매수_기준선(row, get_daily(종목코드, 필요한_일수(row)))
    if 값 is None:
        raise ValueError("일봉 부족")          # 예외는 캐시에 안 남으니 다음 새로고침 때 다시 받는다
    return 값


def 기준선(row) -> float | None:
    """일봉은 하루에 한 번이면 충분하다. 날짜가 바뀌거나 오늘 종가가 정해지면 새로 받는다."""
    if 빈칸(row, 기준_칸):
        return None
    지금 = datetime.now()
    언제 = f"{지금:%Y-%m-%d} {'장마감' if f'{지금:%H:%M}' >= config.CLOSE_FIXED else '장중'}"
    try:
        return _기준선(row["종목코드"], row["매수기준"], row["기간"], row["엔벨롭폭"], 언제)
    except ValueError:
        return None


@st.fragment(run_every="10s")
def 시세표():
    from get_price import get_current_price
    wl = load_watchlist()
    if wl.empty:
        st.info(f"{빈_관심종목} 관심종목 화면에서 먼저 추가하자.")
        st.page_link("pages/관심종목.py", label="관심종목으로 이동")
        return
    rows = []
    try:
        for _, r in wl.iterrows():
            현재가, 선 = get_current_price(r["종목코드"]), 기준선(r)
            rows.append({"종목명": r["종목명"], "종목코드": r["종목코드"], "매수기준": 기준_이름(r), "현재가": 현재가, "매수 기준선": 선,
                         "기준선 대비(%)": (현재가 / 선 - 1) * 100 if 현재가 and 선 else None})
    except Exception as e:
        st.error(f"시세 조회 실패 — 토큰과 .env를 확인하자. ({e})")
        return

    df = pd.DataFrame(rows)
    수치 = ["현재가", "매수 기준선", "기준선 대비(%)"]
    df[수치] = df[수치].astype(float)
    닿음 = [pd.notna(a) and pd.notna(b) and should_buy(a, b) for a, b in zip(df["현재가"], df["매수 기준선"])]

    def 칠하기(row):
        return [f"background-color: {노랑}" if 닿음[row.name] else ""] * len(row)

    theme.소제목("관심종목 시세", f"갱신 {datetime.now():%H:%M:%S} · 10초마다")
    st.dataframe(
        df.style.apply(칠하기, axis=1).format(
            {"현재가": "{:,.0f}", "매수 기준선": "{:,.0f}", "기준선 대비(%)": "{:+.2f}%"}, na_rep="—"),
        hide_index=True, use_container_width=True, placeholder="—")
    모자람 = 빈칸_안내(wl, 기준_칸)
    for m in 모자람:
        st.warning(m)
    if 모자람:
        st.page_link("pages/관심종목.py", label="관심종목으로 이동")
    st.caption(f"노란 줄 {sum(닿음)}종목 / 전체 {len(df)}종목 · 현재가가 매수 기준선보다 {config.MA_TOUCH_BAND:.0%} 위이거나 그 아래면 "
               "노란 줄이다. 엔진이 로그에 적는 매수 조건과 같다. 값을 못 받은 칸은 —로 표시한다.")


시세표()
