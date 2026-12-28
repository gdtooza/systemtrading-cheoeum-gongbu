# Chapter 7 사례 ④ — 마법공식 1단계: 미국 종목 리스트
# 프롬프트: "미국 상장 종목 중 시가총액 5억 달러 이상, 금융주·유틸리티·부동산 제외한 종목 리스트를 CSV로 뽑아줘.
#           NYSE, NASDAQ, AMEX 모두 포함. 컬럼은 티커, 종목명, 섹터, 시가총액으로. yfinance나 finviz 같은 무료 소스에서 받아와도 되고,
#           유료 API 쓰면 어디 쓰는지 알려줘. 파일명은 magic_universe.csv로 저장해줘."
#
# 소스: 나스닥 웹사이트의 종목 스크리너 데이터(무료, 공식 API 아님 — 바뀌거나 막힐 수 있다).
# 막히면 대안: finviz 스크리너(웹 복사), 유료로는 Financial Modeling Prep·Polygon 같은 API.
import pandas as pd
import requests

URL = "https://api.nasdaq.com/api/screener/stocks"
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
제외섹터 = {"Finance", "Utilities", "Real Estate"}


def 거래소(ex: str) -> pd.DataFrame:
    r = requests.get(URL, params={"tableonly": "true", "download": "true", "exchange": ex}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    rows = r.json()["data"]["rows"]
    df = pd.DataFrame(rows)
    df["거래소"] = ex.upper()
    return df


if __name__ == "__main__":
    df = pd.concat([거래소(e) for e in ("nasdaq", "nyse", "amex")], ignore_index=True)
    df["시가총액"] = pd.to_numeric(df["marketCap"], errors="coerce")
    df = df.rename(columns={"symbol": "티커", "name": "종목명", "sector": "섹터"})
    df = df[(df["시가총액"] >= 500_000_000) & (~df["섹터"].isin(제외섹터)) & (df["섹터"].astype(str) != "")]
    df = df[~df["티커"].str.contains(r"\^|/", regex=True)]          # 우선주·워런트 같은 특수 티커 제외
    df["티커"] = df["티커"].str.strip()
    df[["티커", "종목명", "섹터", "시가총액", "거래소"]].sort_values("시가총액", ascending=False) \
        .to_csv("magic_universe.csv", index=False, encoding="utf-8-sig")
    print(f"{len(df)}종목 → magic_universe.csv")
