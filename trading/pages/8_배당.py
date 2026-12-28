# Chapter 7 사례 ③ — 배당을 화면으로
#  - 배당 이력: yfinance로 연도별 배당, 매년 늘었나, 연평균 성장률
#  - SCHD 자동 재투자: 어제·오늘 달러 예수금, 재투자 판단과 살 수량 계산 (주문하지 않는다)
#  - 국내 배당 정보: 공공데이터포털 '금융위원회 주식배당정보'
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더
import json
from datetime import date

import pandas as pd

from disclaimer import 계산예시, 해외안내
from webutil import CH08, need, setup

st = setup("배당", "배당 이력을 보고, 들어온 배당으로 몇 주를 더 살 수 있는지 계산한다.")
t1, t2, t3 = st.tabs(["배당 이력", "SCHD 재투자", "국내 배당 정보"])

with t1:
    티커 = st.text_input("티커", "SCHD")
    if st.button("배당 이력 보기", type="primary"):
        import yfinance as yf
        div = yf.Ticker(티커).dividends
        if div.empty:
            st.warning("배당 기록이 없다.")
        else:
            연간 = div.groupby(div.index.year).sum()
            연간 = 연간[연간.index < date.today().year].tail(10)
            st.bar_chart(연간.rename("주당 연간 배당"), height=240)
            최근5 = 연간.tail(5)
            증가 = all(b > a for a, b in zip(최근5.values, 최근5.values[1:]))
            cagr = (최근5.iloc[-1] / 최근5.iloc[0]) ** (1 / (len(최근5) - 1)) - 1 if len(최근5) > 1 else 0
            c = st.columns(2)
            c[0].metric("최근 5년 매년 증가", "예" if 증가 else "아니오")
            c[1].metric("연평균 배당 성장률(5년)", f"{cagr:.1%}")
            st.dataframe(div.sort_index(ascending=False).head(12).rename("주당 배당"), use_container_width=True)

with t2:
    if need(CH08, "Chapter 7 배당 코드가 필요하다."):
        import schd_reinvest as sr
        최소 = st.number_input("최소 재투자 금액($)", value=float(sr.최소재투자금액), step=10.0)
        st.caption("미국 ETF 배당은 원천징수 뒤(대략 85%) 들어온다. 이 계좌는 배당 재투자 전용으로 쓰는 게 깔끔하다(내가 입금해도 '증가'로 잡힌다).")
        어제 = json.loads(sr.STATE.read_text())["cash"] if sr.STATE.exists() else None
        st.metric("저장된 어제 달러 예수금", "없음 (첫 실행)" if 어제 is None else f"${어제:,.2f}")
        if st.button("오늘 예수금 확인", type="primary"):
            from ls_overseas import get_us_balance, get_us_price
            bal = get_us_balance()
            if bal is None:
                st.error(f"해외 잔고 조회 실패. {해외안내}")
            else:
                오늘 = bal["외화예수금"]
                금액 = sr.판단(어제, 오늘, 최소)
                가격 = get_us_price(sr.티커) if 금액 else None
                st.session_state["schd"] = (오늘, 금액, 가격)
        if "schd" in st.session_state:
            오늘, 금액, 가격 = st.session_state["schd"]
            st.write(f"오늘 달러 예수금 **${오늘:,.2f}**")
            if 금액 > 0 and 가격:
                st.success(f"배당 입금 ${금액:,.2f} 감지 → {sr.티커} {sr.살_수량(금액, 가격)}주 (현재가 ${가격:,.2f})")
                st.info(계산예시)
            elif 금액 > 0:                                       # 배당은 들어왔는데 가격을 모른다
                st.error(f"배당 입금 ${금액:,.2f}는 있는데 {sr.티커} 현재가를 받지 못해 수량을 계산하지 못했다. {해외안내}")
            else:
                st.info("배당 입금 없음.")
            st.caption("저장하면 다음에는 오늘 예수금과 비교한다. 저장하지 않으면 같은 배당이 다시 잡힌다.")
            if st.button("오늘 예수금을 기준으로 저장"):
                sr.STATE.write_text(json.dumps({"date": date.today().isoformat(), "cash": 오늘}))
                del st.session_state["schd"]
                st.rerun()

with t3:
    if need(CH08, "Chapter 7 배당 코드가 필요하다."):
        import dividend_kr
        회사 = st.text_input("회사명", "삼성전자")
        st.caption("공공데이터포털 인증키(.env의 DATA_GO_KR_KEY)가 필요하다. 엔드포인트·변수명은 활용가이드로 확인한다.")
        if st.button("조회"):
            try:
                st.dataframe(pd.DataFrame(dividend_kr.get_dividends(회사)), hide_index=True, use_container_width=True)
            except Exception as e:
                st.error(f"조회 실패: {e}")
