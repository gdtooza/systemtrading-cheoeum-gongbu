# Chapter 7 — 미국 주식용 LS증권 함수 모음 (마법공식, SCHD 재투자에서 쓴다)
#  - g3101     해외주식 현재가
#  - COSOQ00201 해외주식 종합잔고평가 (외화예수금, 보유종목)
# 거래소 코드: 81 = 뉴욕/아멕스(NYSE Arca 포함), 82 = 나스닥
# 조회 함수만 있다. 주문 함수는 저장소에 없다.
# 2026년 12월에 모의투자 키로 시험했을 때는 현재가와 잔고가 조회되지 않았다(지원 여부는 LS증권 안내 확인).
import json
from datetime import date
from pathlib import Path

import _path  # noqa: F401
from disclaimer import 해외안내
from ls_api import call

CACHE = Path(__file__).resolve().parent / "exch_cache.json"


def exch_code(ticker: str) -> str:
    """티커 → LS 거래소 코드. 처음 한 번 yfinance로 거래소를 확인하고 저장해 둔다."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if ticker in cache:
        return cache[ticker]
    import yfinance as yf
    ex = (yf.Ticker(ticker).info or {}).get("exchange", "")
    code = "82" if ex in ("NMS", "NGM", "NCM", "NAS", "NASDAQ") else "81"
    cache[ticker] = code
    CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
    return code


def get_us_price(ticker: str) -> float | None:
    ex = exch_code(ticker)
    body = {"g3101InBlock": {"delaygb": "R", "keysymbol": ex + ticker, "exchcd": ex, "symbol": ticker}}
    out = (call("/overseas-stock/market-data", "g3101", body) or {}).get("g3101OutBlock")
    return float(out["price"]) if out and out.get("price") else None


def get_us_balance() -> dict | None:
    """{외화예수금, 외화주문가능금액, 보유종목: [{티커, 수량, 매도가능수량, 현재가, 평가금액}]} (달러 기준).
    보유 종목이 없으면 '보유종목'이 빈 목록이고, 조회에 실패하면 None — 둘은 다르다."""
    body = {"COSOQ00201InBlock1": {"RecCnt": 1, "BaseDt": date.today().strftime("%Y%m%d"),
                                   "CrcyCode": "USD", "AstkBalTpCode": "00"}}
    data = call("/overseas-stock/accno", "COSOQ00201", body)
    if not data or not any(k.startswith("COSOQ00201OutBlock") for k in data):      # 에러 응답에는 잔고 칸이 없다
        return None
    usd = next((x for x in (data.get("COSOQ00201OutBlock3") or []) if x.get("CrcyCode") == "USD"), {})
    보유 = [{"티커": x.get("ShtnIsuNo", "").strip(), "수량": int(float(x.get("AstkBalQty") or 0)),
           "매도가능수량": int(float(x.get("AstkSellAbleQty") or 0)),
           "현재가": float(x.get("OvrsScrtsCurpri") or 0), "평가금액": float(x.get("FcurrEvalAmt") or 0)}
          for x in (data.get("COSOQ00201OutBlock4") or []) if float(x.get("AstkBalQty") or 0) > 0]
    return {"외화예수금": float(usd.get("FcurrDps") or 0),
            "외화주문가능금액": float(usd.get("FcurrOrdAbleAmt") or 0), "보유종목": 보유}
