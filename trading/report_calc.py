# 매매 기록 통계 계산 (화면과 테스트에서 같이 쓴다)
# 기대값은 책 Ch2 절 06의 공식 그대로: 승률 × 평균수익 + (1 − 승률) × 평균손실
import pandas as pd

WEEK = ["월", "화", "수", "목", "금", "토", "일"]


def summarize(r: pd.Series) -> dict:
    r = pd.to_numeric(r, errors="coerce").dropna()
    n = len(r)
    if n == 0:
        return {"매매수": 0, "승률(%)": 0.0, "평균수익(%)": 0.0, "평균손실(%)": 0.0, "손익비": 0.0, "기대값(%)": 0.0}
    win, loss = r[r > 0], r[r < 0]
    p = len(win) / n
    aw = win.mean() if len(win) else 0.0
    al = loss.mean() if len(loss) else 0.0
    return {"매매수": n, "승률(%)": round(p * 100, 1), "평균수익(%)": round(aw, 2), "평균손실(%)": round(al, 2),
            "손익비": round(aw / abs(al), 2) if al else 0.0, "기대값(%)": round(p * aw + (1 - p) * al, 2)}


def by_group(df: pd.DataFrame, col: str) -> pd.DataFrame:
    rows = [{col: k, **summarize(g["수익률"]), "총수익금": g["수익금"].sum()} for k, g in df.groupby(col)]
    return pd.DataFrame(rows).sort_values("기대값(%)", ascending=False) if rows else pd.DataFrame()


def monthly(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["월"] = pd.to_datetime(d["날짜"]).dt.strftime("%Y-%m")
    t = by_group(d, "월")
    return t.sort_values("월") if len(t) else t


def weekday(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["요일"] = pd.to_datetime(d["날짜"]).dt.weekday.map(lambda i: WEEK[i])
    t = by_group(d, "요일")
    if t.empty:
        return t
    순서 = {w: i for i, w in enumerate(WEEK)}
    return t.sort_values("요일", key=lambda s: s.map(순서))


def equity(df: pd.DataFrame):
    """(날짜별 누적 수익금, 최대 낙폭 금액, 최대 연속 손실 횟수)"""
    d = df.sort_values("날짜")
    cum = d.groupby("날짜")["수익금"].sum().cumsum()
    mdd = float((cum - cum.cummax()).min()) if len(cum) else 0.0
    streak = best = 0
    for v in d["수익률"]:
        streak = streak + 1 if v < 0 else 0
        best = max(best, streak)
    return cum, mdd, best
