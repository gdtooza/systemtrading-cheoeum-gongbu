# Chapter 7 사례 ③ — 배당 자동 재투자 (SCHD)
# 프롬프트: "예수금이 어제보다 최소재투자금액 이상 늘어나 있으면(배당 입금) 그 금액으로 SCHD를 추가 매수하는 코드 짜줘.
#           어제 예수금은 파일에 저장해두고 매일 비교하게."
# SCHD는 미국 ETF라 달러 예수금(외화예수금)을 본다. 하루 한 번 직접 실행한다.
# 저장소 코드는 몇 주를 살 수 있는지 계산까지만 한다. 주문하지 않는다.
# 주의: 내가 직접 입금하거나 다른 종목을 팔아도 예수금이 늘어난다. 이 계좌는 배당 재투자 전용으로 쓰는 게 깔끔하다.
#       미국 ETF 배당은 원천징수 뒤(대략 85%) 들어온다 — 들어온 금액 그대로 쓰면 세후 기준이 된다.
import json
import math
from datetime import date
from pathlib import Path

from ls_overseas import get_us_balance, get_us_price, 해외안내
from disclaimer import 계산예시      # ls_overseas가 trading 폴더를 찾을 수 있게 해 둔 뒤에 불러온다

티커 = "SCHD"
최소재투자금액 = 50.0                     # 달러
STATE = Path(__file__).resolve().parent / "prev_cash.json"


def 판단(어제: float | None, 오늘: float, 최소: float = 최소재투자금액) -> float:
    """재투자할 금액(달러). 0이면 할 일 없음."""
    if 어제 is None:
        return 0.0
    증가 = 오늘 - 어제
    return 증가 if 증가 >= 최소 else 0.0


def 살_수량(금액: float, 가격: float) -> int:
    return math.floor(금액 / 가격)


if __name__ == "__main__":
    bal = get_us_balance()
    if bal is None:
        raise SystemExit(f"해외 잔고 조회 실패. {해외안내}")
    오늘 = bal["외화예수금"]
    어제 = json.loads(STATE.read_text())["cash"] if STATE.exists() else None
    금액 = 판단(어제, 오늘)
    print(f"어제 ${어제} → 오늘 ${오늘:,.2f}")
    if 금액 > 0:
        가격 = get_us_price(티커)
        if not 가격:                        # 어제 예수금을 그대로 두어야 다음에 이 배당을 다시 알아본다
            raise SystemExit(f"{티커} 현재가를 받지 못해 수량을 계산하지 못했다. {해외안내}")
        print(f"배당 입금 ${금액:,.2f} 감지 → {티커} {살_수량(금액, 가격)}주 (현재가 ${가격:,.2f}). {계산예시}")
    else:
        print("배당 입금 없음")
    STATE.write_text(json.dumps({"date": date.today().isoformat(), "cash": 오늘}))
