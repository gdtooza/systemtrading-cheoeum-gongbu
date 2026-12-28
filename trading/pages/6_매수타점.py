# Chapter 7 사례 ② — 매수 타점 계산기를 화면으로
# 프롬프트: "pages/6_매수타점.py를 만들어줘. buy_targets.csv를 표로 보여주고, 현재가가 매수 목표가까지
#           몇 % 남았는지 열을 추가해줘. 1% 안으로 들어온 종목은 초록색으로."
# 장 끝난 뒤 버튼 한 번: 관심종목마다 일봉(t8451)을 받아 내일의 매수 목표가·손절가·익절가를 뽑는다. → buy_targets.csv
# 매수 목표가는 엔진(strategy_pullback.py)의 매수_기준선()으로 계산한다. 손절률·목표수익률·폭은 관심종목에 적은 값을 쓴다.
# 엔진은 buy_targets.csv를 읽지 않는다. 장이 열리면 같은 함수로 다시 계산한다.
import sys as _sys
import pathlib as _pl
import time

_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더

import pandas as pd

import config
from disclaimer import 빈_관심종목
from strategy_pullback import load_watchlist, should_buy, 기준_이름, 기준_칸, 끝난_날만, 매수_기준선, 빈칸, 빈칸_안내, 필요한_일수
from webutil import HERE, setup

st = setup("매수 타점", "관심종목에 넣은 숫자로 매수 기준선과 손절·익절 값을 미리 계산한다. 숫자는 관심종목 화면에서 고친다.")
OUT = HERE / "buy_targets.csv"
부근 = config.MA_TOUCH_BAND
쓰는칸 = (*기준_칸, "목표수익률", "손절률")              # 이 화면의 계산에 필요한 칸
wl = load_watchlist()
if wl.empty:
    st.info(f"{빈_관심종목} 관심종목 화면에서 먼저 추가하자.")
    st.page_link("pages/관심종목.py", label="관심종목으로 이동")
    st.stop()
for m in 빈칸_안내(wl, 쓰는칸):
    st.warning(m)
st.page_link("pages/관심종목.py", label="관심종목에서 고치기")


def 현재가_받기() -> dict:
    from get_price import get_quote
    가격 = {}
    for code in wl["종목코드"]:
        가격[code] = (get_quote(code) or {}).get("현재가") or None
        time.sleep(0.3)
    return 가격


c1, c2, _ = st.columns([1.4, 1, 3])
if c1.button("관심종목 전체 계산", type="primary", use_container_width=True):
    from get_price import get_daily
    rows, bar = [], st.progress(0.0)
    for i, (_, r) in enumerate(wl.iterrows(), 1):
        if 빈칸(r, 쓰는칸):
            continue
        d = get_daily(r["종목코드"], 필요한_일수(r))
        time.sleep(1)                                   # 호출 사이 1초
        bar.progress(i / len(wl), text=f"{r['종목명']} ({i}/{len(wl)})")
        if d.empty:
            st.warning(f"{r['종목명']}: 일봉을 받지 못했다. 잠시 뒤 다시 계산하자.")
            continue
        기준선 = 매수_기준선(r, d)
        if 기준선 is None:
            st.warning(f"{r['종목명']}: {기준_이름(r)}을(를) 계산할 만큼 일봉이 없다. 엔진도 이 종목의 매수 조건은 보지 않는다.")
            continue
        d = 끝난_날만(d)
        rows.append({"종목코드": r["종목코드"], "종목명": r["종목명"], "매수전략": 기준_이름(r),
                     "목표수익률": r["목표수익률"], "손절률": r["손절률"],
                     "기준일": d["date"].iloc[-1].strftime("%Y-%m-%d"), "종가": int(d["close"].iloc[-1]),
                     "매수목표가": round(기준선), "손절가": round(기준선 * (1 - r["손절률"] / 100)),
                     "익절가": round(기준선 * (1 + r["목표수익률"] / 100))})
    bar.empty()
    pd.DataFrame(rows, columns=["종목코드", "종목명", "매수전략", "목표수익률", "손절률", "기준일", "종가",
                                "매수목표가", "손절가", "익절가"]).to_csv(OUT, index=False, encoding="utf-8-sig")
    st.session_state["bt_현재가"] = 현재가_받기()
    st.success(f"{len(rows)}종목 → buy_targets.csv")
if c2.button("현재가 갱신", use_container_width=True):
    st.session_state["bt_현재가"] = 현재가_받기()

# 표는 늘 지금 관심종목으로 그린다. 계산한 뒤에 매수기준이나 손절률을 바꾼 종목은 가격 칸을 비워 둔다.
표 = wl[["종목코드", "종목명", "목표수익률", "손절률"]].copy()
표["매수기준"] = [기준_이름(r) for _, r in wl.iterrows()]
계산 = pd.read_csv(OUT, dtype={"종목코드": str}) if OUT.exists() else pd.DataFrame()
맞춤 = ["종목코드", "매수기준", "목표수익률", "손절률"]
가격칸 = ["매수목표가", "손절가", "익절가", "기준일"]
if len(계산) and {"매수전략", "목표수익률", "손절률", *가격칸} <= set(계산.columns):
    계산 = 계산.rename(columns={"매수전략": "매수기준"})
    표 = 표.merge(계산[맞춤 + 가격칸].drop_duplicates(맞춤), on=맞춤, how="left")
else:
    표[가격칸] = None
표["현재가"] = 표["종목코드"].map(st.session_state.get("bt_현재가", {}))
for 칸 in ("매수목표가", "손절가", "익절가", "현재가"):
    표[칸] = pd.to_numeric(표[칸], errors="coerce")
표["목표가까지"] = 표["매수목표가"] / 표["현재가"] - 1
닿음 = [pd.notna(a) and pd.notna(b) and should_buy(a, b) for a, b in zip(표["현재가"], 표["매수목표가"])]

보여 = 표[["종목명", "종목코드", "매수기준", "목표수익률", "손절률", "매수목표가", "손절가", "익절가", "현재가", "목표가까지"]]
sty = (
    보여.style
    .format({"목표수익률": "{:g}%", "손절률": "{:g}%", "매수목표가": "{:,.0f}", "손절가": "{:,.0f}", "익절가": "{:,.0f}",
             "현재가": "{:,.0f}", "목표가까지": "{:+.1%}"}, na_rep="—")
    .apply(lambda r: ["background-color: #E8F8EF" if 닿음[r.name] else ""] * len(r), axis=1)
    .set_properties(subset=["목표가까지"], **{"font-weight": "700"})
)
st.dataframe(sty, hide_index=True, use_container_width=True, placeholder="—",
             column_config={"매수목표가": "매수 목표가", "목표가까지": "목표가까지(%)"})

빈종목 = 표.loc[표["매수목표가"].isna(), "종목명"].astype(str).tolist()
if len(빈종목) == len(표):
    st.info("가격 칸은 아직 비어 있다. 장 마감 뒤 '관심종목 전체 계산'을 누르면 채워진다.")
elif 빈종목:
    st.warning(f"가격이 빈 종목: {', '.join(빈종목)}. 새로 넣었거나 숫자를 바꾼 종목이면 다시 계산하자.")
if len(빈종목) < len(표):
    기준일 = ", ".join(sorted(표["기준일"].dropna().unique()))
    st.caption(f"매수 목표가는 {기준일} 종가까지로 계산했다. 하루가 지나면 다시 계산한다.")
    if any(닿음):
        st.success(f"매수 조건에 닿은 종목 {sum(닿음)}개 — 초록 줄")
    st.download_button("CSV 내려받기", 표.to_csv(index=False).encode("utf-8-sig"), "buy_targets.csv", "text/csv")
st.caption(f"**매수 조건**: 현재가가 매수 목표가보다 {부근:.0%} 위까지 내려오면 닿은 것으로 본다. 그보다 더 내려가 있어도 같다. "
           "엔진은 주문하지 않고 로그만 남긴다. 이 표를 읽지 않고, 장이 열리면 같은 방법으로 기준선을 다시 계산한다.")
st.caption("손절가와 익절가는 매수 목표가에 샀을 때의 값이다. 엔진은 실제로 산 값(평균단가)을 기준으로 본다.")
st.info("목표가·손절가·익절가는 당신이 넣은 종목과 숫자로 계산한 예시다. 매수·매도 추천이 아니다.")
