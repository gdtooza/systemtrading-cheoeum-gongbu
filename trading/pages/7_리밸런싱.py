# Chapter 7 사례 ④ — 퀀트 리밸런싱을 화면으로
# 프롬프트: "pages/7_리밸런싱.py를 만들어줘. 올해 명단과 지금 보유 종목을 비교해서 팔 종목·살 종목·그대로 둘 종목을
#           표 세 개로 보여주고, 각각 예상 주문 금액도. 영구포트폴리오처럼 비중을 맞추는 전략이면 현재 비중과 목표 비중을
#           막대그래프로 나란히. 하단 '확인했다' 체크박스를 켜야 '주문 실행' 버튼이 살아나게."
# 저장소 화면은 계획표까지만 보여 준다. 주문하지 않는다.
# 계산은 ch07_strategies의 permanent_rebalance.plan, magic_rebalance.plan을 그대로 쓴다.
import sys as _sys
import pathlib as _pl
import time

_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더

import pandas as pd
import plotly.graph_objects as go

from disclaimer import 계산예시, 해외안내
from webutil import CH08, need, setup

st = setup("리밸런싱", f"목표와 지금 보유를 비교해 사고팔 수량을 계산한다. {계산예시}")
if not need(CH08, "Chapter 7 리밸런싱 코드가 필요하다."):
    st.stop()


def 세_표(표: pd.DataFrame, 이름열: str, 금액열: str = "예상금액"):
    """매도·매수·유지 세 칸으로 나눠 보여 준다."""
    cols = st.columns(3)
    for i, k in enumerate(["매도", "매수", "유지"]):
        부분 = 표[표["구분"] == k]
        with cols[i]:
            st.markdown(f"**{k}** · {len(부분)}종목")
            if 부분.empty:
                st.caption("없음")
            else:
                보여줄 = [이름열, "수량", 금액열]
                st.dataframe(부분[[c for c in 보여줄 if c in 부분.columns]].round(2),
                             hide_index=True, use_container_width=True)


t1, t2 = st.tabs(["영구포트폴리오 (국내 ETF)", "마법공식 (미국 주식)"])

with t1:
    import permanent_rebalance as pr
    W = CH08 / "target_weights.csv"
    목표 = st.data_editor(pd.read_csv(W, dtype={"종목코드": str}), num_rows="dynamic", hide_index=True, key="tw")
    c1, c2 = st.columns(2)
    if c1.button("목표 비중 저장"):
        목표.to_csv(W, index=False, encoding="utf-8-sig")
        st.success("target_weights.csv 저장")
    허용 = c2.number_input("허용폭 (%p)", value=5.0, step=1.0) / 100
    if abs(목표["목표비중"].astype(float).sum() - 100) > 0.01:
        st.warning(f"목표 비중 합이 {목표['목표비중'].astype(float).sum()}%다. 100%가 되게 맞추자.")

    if st.button("계획 세우기", type="primary", key="pp"):
        from get_holdings import get_holdings
        from get_price import get_quote
        h = get_holdings()
        if not h:
            st.error("잔고 조회 실패 — 토큰과 .env를 확인하자.")
        else:
            보유 = {x["종목코드"]: {"수량": x["잔고수량"], "평균단가": x["평균단가"]} for x in h["보유종목"]}
            가격 = {c: (get_quote(c) or {}).get("현재가", 0) for c in 목표["종목코드"]}
            못받음 = [c for c, p in 가격.items() if not p]
            if 못받음:
                st.session_state.pop("pp_plan", None)
                st.error(f"현재가를 받지 못한 종목이 있다: {', '.join(못받음)}. 계획을 세우지 않았다.")
            else:
                st.session_state["pp_plan"] = (pr.plan(목표, 보유, h["추정D2예수금"], 가격, 허용), h["추정D2예수금"])
    if "pp_plan" in st.session_state:
        표, 예수금 = st.session_state["pp_plan"]
        fig = go.Figure()
        fig.add_bar(name="현재", x=표["종목명"], y=표["현재비중(%)"], marker_color="#1B6CE3")
        fig.add_bar(name="목표", x=표["종목명"], y=표["목표비중(%)"], marker_color="#03C75A")
        fig.update_layout(barmode="group", height=280, margin=dict(l=10, r=10, t=30, b=10),
                          yaxis_title="비중(%)", legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, use_container_width=True)
        세_표(표, "종목명")
        st.caption(f"예수금 {예수금:,.0f}원 · 예상 수수료 {표['예상수수료'].sum():,}원 · 예상 세금 {표['예상세금'].sum():,}원 "
                   f"(국내 상장 해외·원자재·채권 ETF 매매차익 15.4% 대략 — 계좌별로 다르다)")
        if (표["구분"] == "유지").all():
            st.success("모든 자산이 허용 범위 안이다. 오늘은 할 일 없음.")
        else:
            st.info(계산예시)

with t2:
    import magic_rebalance as mr
    R = CH08 / "magic_ranking.csv"
    if not R.exists():
        st.info("magic_ranking.csv가 없다. 먼저 마법공식 순위를 계산하자(퀀트 화면 또는 ch07의 magic_screen_sp500.py).")
        st.page_link("pages/0_퀀트.py", label="퀀트로 이동")
    else:
        명단 = pd.read_csv(R)["티커"].astype(str)
        상위 = st.number_input("상위 몇 종목을 들고 갈까", value=None, min_value=1, max_value=len(명단), step=1,
                             placeholder=f"직접 넣는다 (예: {min(mr.상위N, len(명단))})",
                             on_change=lambda: st.session_state.pop("mp_plan", None))   # 숫자를 바꾸면 전에 만든 계획표를 지운다
        전체균등 = st.toggle("남은 종목까지 전체를 다시 같은 금액으로 맞추기", value=False)
        st.caption(f"순위 파일에는 {len(명단)}종목이 있다. 위에서부터 넣은 수만큼만 올해 명단으로 본다. 전용 계좌라고 보고 계산한다. 계좌의 보유 종목 = 지난해 명단.")
        if st.button("올해 명단과 비교하기", type="primary", key="mp", disabled=상위 is None):
            from ls_overseas import get_us_balance, get_us_price
            bal = get_us_balance()
            if bal is None:
                st.error(f"해외 잔고 조회 실패. {해외안내}")
            else:
                리스트 = 명단.head(int(상위)).tolist()
                보유 = {x["티커"]: x["수량"] for x in bal["보유종목"]}
                가격 = {}
                for t in set(리스트) | set(보유):
                    가격[t] = get_us_price(t) or 0
                    time.sleep(0.2)
                못받음 = mr.가격_없는것(가격)
                if 못받음:
                    st.session_state.pop("mp_plan", None)        # 전에 만든 계획표를 지운다
                    st.error(f"현재가를 받지 못한 종목이 있다: {', '.join(못받음)}. 계획을 세우지 않았다. {해외안내}")
                else:
                    st.session_state["mp_plan"] = (mr.plan(리스트, 보유, bal["외화주문가능금액"], 가격, 전체균등), bal["외화주문가능금액"])
        if "mp_plan" in st.session_state:
            표, 예수금 = st.session_state["mp_plan"]
            세_표(표.round(2), "티커")
            st.caption(f"달러 예수금 ${예수금:,.2f}. 판 종목 이익은 해외주식 양도소득세 대상(연 250만 원 공제, 손익 통산) — 매년 확인.")
            st.info(계산예시)
