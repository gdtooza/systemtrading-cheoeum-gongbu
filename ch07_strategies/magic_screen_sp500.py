# Chapter 7 사례 ④ — 마법공식 스크리닝 (S&P500)
# 프롬프트: "S&P500을 대상으로 조엘의 마법공식(이익수익률·자본수익률) 순위를 매기는 파이썬 코드를 작성해줘.
#           금융·유틸리티는 제외하고, 상위 20개를 표와 CSV로 출력해줘."
#
# 출처: 조엘 그린블랫(Joel Greenblatt)의 마법공식, 『The Little Book That Beats the Market』(2005).
#       이 코드는 그 아이디어를 야후 파이낸스 데이터로 단순화한 학습용 구현이다. 원저자와 무관하다.
#
# 이익수익률(EY) = EBIT ÷ 기업가치(EV)
# 자본수익률(ROC) = EBIT ÷ (순운전자본 + 순유형고정자산)
# 두 순위를 더해 작은 순서가 상위. 결과는 magic_ranking.csv (다음 단계 magic_rebalance.py가 읽는다)
# 명단: 위키피디아 S&P500 표. 헤더 없이 받으면 403이라 User-Agent를 붙인다.
# 저자 필터: 배당수익률 0 초과만 남긴다(일시적으로 실적이 튄 종목 거르기). 끄려면 --no-div
import queue
import sys
import threading
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

상위N = 20                 # 책 프롬프트의 숫자. 실행할 때 원하는 숫자를 주면 그만큼 뽑는다: python magic_screen_sp500.py 10
WIKI = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"


def sp500() -> pd.DataFrame:
    html = requests.get(WIKI, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    t = pd.read_html(StringIO(html))[0]
    t = t.rename(columns={"Symbol": "티커", "Security": "종목명", "GICS Sector": "섹터"})
    t["티커"] = t["티커"].str.replace(".", "-", regex=False)      # BRK.B → BRK-B (yfinance 표기)
    return t[~t["섹터"].isin(["Financials", "Utilities"])][["티커", "종목명", "섹터"]]


def _row(df: pd.DataFrame, *names):
    if df is None or getattr(df, "empty", True):
        return None
    for n in names:
        if n in df.index:
            v = df.loc[n].dropna()
            if len(v):
                return float(v.iloc[0])          # 가장 최근 연도
    return None


def 지표(티커: str) -> dict | None:
    try:
        tk = yf.Ticker(티커)
        info = tk.info or {}
        inc, bs = tk.income_stmt, tk.balance_sheet
        ebit = _row(inc, "EBIT", "Operating Income")
        ev = info.get("enterpriseValue")
        유동자산 = _row(bs, "Current Assets")
        유동부채 = _row(bs, "Current Liabilities")
        현금 = _row(bs, "Cash And Cash Equivalents") or 0
        순유형자산 = _row(bs, "Net PPE")
        if None in (ebit, ev, 유동자산, 유동부채, 순유형자산) or ev <= 0:
            return None
        순운전자본 = max(유동자산 - 현금 - 유동부채, 0)            # 그린블라트: 초과 현금은 뺀다
        투하자본 = 순운전자본 + 순유형자산
        if 투하자본 <= 0:
            return None
        return {"이익수익률": ebit / ev, "자본수익률": ebit / 투하자본,
                "배당수익률": info.get("dividendYield") or 0, "시가총액": info.get("marketCap")}
    except Exception:
        return None


def 지표_제한(티커: str, 초: int = 25) -> dict | None:
    """한 종목이 응답 없이 멈추면 넘어간다. 대기 스레드는 데몬이라 종료를 막지 않는다."""
    q: queue.Queue = queue.Queue(1)

    def run():
        q.put(지표(티커))

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(초)
    if t.is_alive() or q.empty():
        return None
    return q.get()


def 순위표(df: pd.DataFrame, 배당만: bool = False) -> pd.DataFrame:
    if df.empty:
        raise ValueError("재무를 가져온 종목이 없습니다. 네트워크 또는 yfinance 응답을 확인하세요.")
    if 배당만:
        df = df[df["배당수익률"] > 0]
        if df.empty:
            raise ValueError("배당수익률 0 초과 종목이 없습니다.")
    df = df.copy()
    df["EY순위"] = df["이익수익률"].rank(ascending=False)
    df["ROC순위"] = df["자본수익률"].rank(ascending=False)
    df["순위합"] = df["EY순위"] + df["ROC순위"]
    return df.sort_values("순위합").reset_index(drop=True)


def 순위매기기(저장경로, 상위: int = 상위N, 배당만: bool = False, 진행=None, 대기: float = 0.3) -> pd.DataFrame:
    """S&P500을 다시 읽어 상위 몇 개를 저장한다. 파일은 계산이 끝난 뒤에만 바꾼다."""
    univ = sp500()
    rows = []
    실패연속 = 0
    전체 = len(univ)
    for i, r in enumerate(univ.itertuples(), 1):
        m = 지표_제한(r.티커)
        if m:
            rows.append({"티커": r.티커, "종목명": r.종목명, "섹터": r.섹터, **m})
            실패연속 = 0
        else:
            실패연속 += 1
            if 실패연속 >= 8:
                time.sleep(20)
                실패연속 = 0
        if 진행:
            진행(i, 전체, len(rows), r.티커)
        elif i % 50 == 0:
            print(f"{i}/{전체} 진행, 성공 {len(rows)}", flush=True)
        time.sleep(대기)
    결과 = 순위표(pd.DataFrame(rows), 배당만).head(상위)
    경로 = Path(저장경로)
    임시 = 경로.with_suffix(".tmp.csv")
    결과.to_csv(임시, index=False, encoding="utf-8-sig")
    임시.replace(경로)
    return 결과


if __name__ == "__main__":
    try:
        개수 = next((int(a) for a in sys.argv[1:] if a.isdigit() and int(a) > 0), 상위N)
        결과 = 순위매기기("magic_ranking.csv", 개수, 배당만="--no-div" not in sys.argv)
    except ValueError as e:
        sys.exit(str(e))
    print(f"대상 계산 완료, 상위 {len(결과)}종목")
    print(결과[["티커", "종목명", "섹터", "이익수익률", "자본수익률", "순위합"]].round(3).to_string())
    print("\nmagic_ranking.csv 저장 완료. 정한 조건으로 계산한 순서다. 추천 목록이 아니다.")
