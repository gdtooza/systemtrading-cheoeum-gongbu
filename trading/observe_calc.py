# 델타 관찰 계산 — 엑셀 「공돌투자자 델타 관찰 시트」(v5)와 같은 규칙 (Chapter 2 절 06)
# 한 줄 = 기준선(7일선 등) 부근에 온 하루.
#   매수가 = 기준선 값 × (1 + 델타)  (소수 둘째 자리 반올림)
#   당일 저가 ≤ 매수가 → 체결
#   체결 후: 이후 최고가 ≥ 매수가×(1+익절) → 익절 / min(당일 저가, 이후 최저가) ≤ 매수가×(1−손절) → 손절
#            둘 다 닿으면 '둘 다' 설정(기본 손절) / 둘 다 아니면 N일 후 종가로 기간청산 / 종가가 없으면 미정
#   손절 기준(basis)
#     장중: min(당일 저가, 이후 최저가) ≤ 손절가 → 손절, 수익률 −손절%  (손절가에 걸어 둔 주문이 체결된 것으로 본다)
#     종가: 이후 최저 종가 ≤ 손절가 → 손절, 수익률 = (이후 최저 종가 − 매수가) ÷ 매수가
#           장중에 손절가를 깼어도 종가가 회복하면 버틴다. 대신 종가에 팔므로 손실이 −손절%보다 커질 수 있다.
#           이후 최저 종가가 비어 있으면 N일 후 종가로 판단한다.
import math

import pandas as pd

COLS = ["종목명", "날짜", "기준선 종류", "기준선 값", "당일 저가", "이후 최고가", "이후 최저가", "이후 최저 종가", "N일 후 종가", "메모"]
BASES = ["장중", "종가"]
DELTAS = [-0.03, -0.025, -0.02, -0.015, -0.01, -0.005, 0.0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03]


def _num(v):
    try:
        f = float(v)
        return None if math.isnan(f) else f
    except (TypeError, ValueError):
        return None


def judge(row, delta: float, tp: float, sl, both: str = "손절", basis: str = "장중"):
    """(체결 여부, 결과, 수익률). 체결 안 되면 (False, '미체결' 또는 '', None)"""
    L, low, hi, lo2, clo, cl = (_num(row.get(c)) for c in
                                ("기준선 값", "당일 저가", "이후 최고가", "이후 최저가", "이후 최저 종가", "N일 후 종가"))
    if L is None or low is None or L <= 0:
        return False, "", None
    buy = round(L * (1 + delta), 2)
    if low > buy:
        return False, "미체결", None
    if basis == "종가":
        c = clo if clo is not None else cl
        hit_sl = bool(sl) and c is not None and c <= buy * (1 - sl)
        sl_ret = (c - buy) / buy if hit_sl else None
    else:
        lowest = min(low, lo2) if lo2 is not None else low
        hit_sl = bool(sl) and lowest <= buy * (1 - sl)
        sl_ret = -sl if hit_sl else None
    hit_tp = hi is not None and hi >= buy * (1 + tp)
    if hit_sl and hit_tp:
        return True, ("익절" if both == "익절" else "손절"), (tp if both == "익절" else sl_ret)
    if hit_tp:
        return True, "익절", tp
    if hit_sl:
        return True, "손절", sl_ret
    if cl is not None:
        return True, "기간청산", (cl - buy) / buy
    return True, "미정", None


def stats(df: pd.DataFrame, delta: float, tp: float, sl, both: str = "손절", basis: str = "장중") -> dict:
    rows = df.to_dict("records")
    res = [judge(r, delta, tp, sl, both, basis) for r in rows]
    신호 = sum(1 for r in rows if (_num(r.get("기준선 값")) or 0) > 0)
    체결 = sum(1 for f, _, _ in res if f)
    rets = [x for f, _, x in res if f and x is not None]
    win = [x for x in rets if x > 0]
    loss = [x for x in rets if x < 0]
    p = len(win) / len(rets) if rets else 0.0
    aw = sum(win) / len(win) if win else 0.0
    al = sum(loss) / len(loss) if loss else 0.0
    return {"델타": delta, "신호": 신호, "체결": 체결, "체결률": 체결 / 신호 if 신호 else 0.0,
            "익절": sum(1 for _, k, _ in res if k == "익절"), "손절": sum(1 for _, k, _ in res if k == "손절"),
            "기간청산": sum(1 for _, k, _ in res if k == "기간청산"), "미정": sum(1 for _, k, _ in res if k == "미정"),
            "승률": p, "평균수익": aw, "평균손실": al, "손익비": aw / abs(al) if al else 0.0,
            "기대값": p * aw + (1 - p) * al, "수익률합계": sum(rets)}


def compare(df: pd.DataFrame, tp: float, sl, both: str = "손절", deltas=DELTAS, basis: str = "장중") -> pd.DataFrame:
    return pd.DataFrame([stats(df, d, tp, sl, both, basis) for d in deltas])


def rows_detail(df: pd.DataFrame, delta: float, tp: float, sl, both: str = "손절", basis: str = "장중") -> pd.DataFrame:
    out = df.copy()
    r = [judge(x, delta, tp, sl, both, basis) for x in df.to_dict("records")]
    L = pd.to_numeric(out["기준선 값"], errors="coerce")
    out["저점 이격률"] = (pd.to_numeric(out["당일 저가"], errors="coerce") - L) / L
    out["매수가"] = (L * (1 + delta)).round(2)
    out["체결"] = ["O" if f else ("X" if k == "미체결" else "") for f, k, _ in r]
    out["결과"] = [k if f else "" for f, k, _ in r]
    out["수익률"] = [x for _, _, x in r]
    return out
