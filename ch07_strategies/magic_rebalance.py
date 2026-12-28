# Chapter 7 사례 ④ — 마법공식 리밸런싱 (1년에 한 번)
# 프롬프트:
#  ① "올해 명단(magic_ranking.csv)과 지금 보유 종목을 비교해서, 명단에서 빠진 종목은 팔고 새로 들어온 종목은 사는 코드 짜줘.
#     계속 남은 종목은 그대로 둬. LS증권 해외주식 API 써줘."
#  ② "판 돈이랑 예수금을 합쳐서 새 종목을 같은 금액씩 사게 해줘."
#  ③ "주문 전에 팔 종목, 살 종목, 그대로 둘 종목을 표로 보여주고, y를 눌러야 주문이 나가게 해줘."
#
# 전제: 마법공식 '전용 계좌'다. 계좌의 보유 종목 = 지난해 명단. (다른 종목이 섞여 있으면 그것까지 '매도'로 나온다)
# 명단은 magic_ranking.csv의 순위 전체가 아니라 상위 몇 종목(아래 상위N)만 쓴다.
# 실행: python magic_rebalance.py [--all-equal]
# 저장소 코드는 계획표까지만 보여 준다. 주문하지 않는다.
#   --all-equal : 남은 종목까지 포함해 전체를 다시 같은 금액으로 맞춘다(두 번째 방법). 기본은 새 종목만 균등 매수.
import math
import sys
import time

import pandas as pd

from ls_overseas import get_us_balance, get_us_price, 해외안내
from disclaimer import 계산예시      # ls_overseas가 trading 폴더를 찾을 수 있게 해 둔 뒤에 불러온다

상위N = 30          # 순위 위에서부터 몇 종목을 명단으로 볼까 (예시). magic_buy.py도 이 값을 쓴다


def plan(명단: list[str], 보유: dict[str, int], 예수금: float, 가격: dict[str, float], 전체균등: bool = False) -> pd.DataFrame:
    """숫자만 받아 계획표를 만든다. 보유={티커: 수량}, 가격={티커: 달러}"""
    판매 = [t for t in 보유 if t not in 명단]
    유지 = [t for t in 보유 if t in 명단]
    신규 = [t for t in 명단 if t not in 보유]
    rows = [{"티커": t, "구분": "매도", "수량": 보유[t], "예상금액": 보유[t] * 가격[t]} for t in 판매]
    판돈 = sum(r["예상금액"] for r in rows)

    if 전체균등:
        총자산 = 판돈 + 예수금 + sum(보유[t] * 가격[t] for t in 유지)
        목표 = 총자산 / len(명단)
        for t in 유지:
            차이 = 목표 - 보유[t] * 가격[t]
            q = math.floor(abs(차이) / 가격[t]) if 가격[t] else 0
            if q > 0:
                rows.append({"티커": t, "구분": "매수" if 차이 > 0 else "매도", "수량": q, "예상금액": q * 가격[t]})
            else:
                rows.append({"티커": t, "구분": "유지", "수량": 보유[t], "예상금액": 보유[t] * 가격[t]})
        종목당 = 목표
    else:
        rows += [{"티커": t, "구분": "유지", "수량": 보유[t], "예상금액": 보유[t] * 가격[t]} for t in 유지]
        종목당 = (판돈 + 예수금) / len(신규) if 신규 else 0
    for t in 신규:
        q = math.floor(종목당 / 가격[t]) if 가격.get(t) else 0
        rows.append({"티커": t, "구분": "매수", "수량": q, "예상금액": q * 가격.get(t, 0)})
    return pd.DataFrame(rows)


def 가격_없는것(가격: dict[str, float]) -> list[str]:
    """현재가를 받지 못한 종목. 하나라도 있으면 계획을 세우지 않는다."""
    return sorted(t for t, p in 가격.items() if not p or p <= 0)


if __name__ == "__main__":
    전체균등 = "--all-equal" in sys.argv
    명단 = pd.read_csv("magic_ranking.csv")["티커"].astype(str).head(상위N).tolist()
    bal = get_us_balance()
    if bal is None:
        sys.exit(f"해외 잔고 조회 실패. {해외안내}")
    보유 = {x["티커"]: x["수량"] for x in bal["보유종목"]}
    가격 = {}
    for t in set(명단) | set(보유):
        가격[t] = get_us_price(t) or 0
        time.sleep(0.2)
    못받음 = 가격_없는것(가격)
    if 못받음:                              # 금액을 잘못 나누지 않게 멈춘다
        sys.exit(f"현재가를 받지 못한 종목이 있다: {', '.join(못받음)}. 계획을 세우지 않았다. {해외안내}")
    표 = plan(명단, 보유, bal["외화주문가능금액"], 가격, 전체균등)
    print(f"올해 명단: magic_ranking.csv의 상위 {len(명단)}종목\n")
    print(표.round(2).to_string(index=False))
    print(f"\n달러 예수금 ${bal['외화주문가능금액']:,.2f}  (매도 {sum(표['구분'] == '매도')} / 매수 {sum(표['구분'] == '매수')} / 유지 {sum(표['구분'] == '유지')})")

    print(계산예시)
