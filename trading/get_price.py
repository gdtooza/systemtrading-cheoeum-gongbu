# Chapter 6 절 03 — 현재가
# 프롬프트: "LS증권 REST API로 삼성전자(005930) 현재가 조회하는 코드 짜줘. 토큰은 앞에서 발급한 거 쓰고.
#           API 명세는 첨부한 ls-openapi-tr-guides.json의 t1101 항목 참고."
#           "위 코드를 get_current_price(종목코드) 함수로 만들어줘. 현재가만 숫자로 리턴하게. 파일명은 get_price.py로 저장해줘."
# 덧붙임: 호가(get_quote), 이평선 계산용 일봉(get_daily, t8451)도 여기에 둔다.
from datetime import date, timedelta

import pandas as pd

from ls_api import call, plain_code, 이름_정리


def get_quote(종목코드: str) -> dict | None:
    """현재가와 매도1호가·매수1호가."""
    data = call("/stock/market-data", "t1101", {"t1101InBlock": {"shcode": plain_code(종목코드)}})
    out = (data or {}).get("t1101OutBlock")
    if not out:
        return None
    return {"종목명": 이름_정리(out.get("hname")), "현재가": int(out["price"]),
            "매도1호가": int(out.get("offerho1") or 0), "매수1호가": int(out.get("bidho1") or 0),
            "등락율": float(out.get("diff") or 0)}


def get_current_price(종목코드: str) -> int | None:
    q = get_quote(종목코드)
    return q["현재가"] if q else None


def get_daily(종목코드: str, 일수: int = 150) -> pd.DataFrame:
    """최근 N 거래일 일봉 (t8451). 날짜 오름차순. 실패하면 빈 표."""
    오늘 = date.today()
    body = {"t8451InBlock": {
        "shcode": plain_code(종목코드), "gubun": "2", "qrycnt": min(일수, 500),
        "sdate": (오늘 - timedelta(days=int(일수 * 1.6) + 10)).strftime("%Y%m%d"),
        "edate": 오늘.strftime("%Y%m%d"), "cts_date": "", "comp_yn": "N", "sujung": "Y",
        "exchgubun": "K"}}
    data = call("/stock/chart", "t8451", body)
    rows = (data or {}).get("t8451OutBlock1") or []
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)[["date", "open", "high", "low", "close", "jdiff_vol"]]
    df = df.rename(columns={"jdiff_vol": "volume"})
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date").tail(일수).reset_index(drop=True)


if __name__ == "__main__":
    print("삼성전자 현재가:", get_current_price("005930"))
    print(get_quote("005930"))
