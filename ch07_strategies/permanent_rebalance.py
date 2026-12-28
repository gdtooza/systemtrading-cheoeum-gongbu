# Chapter 7 사례 ④ — 영구포트폴리오 리밸런싱
# 프롬프트:
#  ① "영구포트폴리오 리밸런싱 코드 짜줘. 현재 잔고에서 각 ETF 비중을 계산하고, 25%에서 벗어난 자산을 매수·매도해서 균형 맞추는 코드.
#     LS증권 API 써줘. 주식(25%) KODEX 미국S&P500 / 금(25%) KODEX 골드선물(H) / 현금성(25%) KODEX CD금리액티브(합성) /
#     채권(25%) TIGER 미국채10년선물"   → 목표 비중은 target_weights.csv로 관리 (공통 코드 구조)
#  ② "매도 주문 먼저 체결 확인하고 나서 매수 주문 넣는 순서로 짜줘."
#  ③ "목표 비중에서 5% 이상 벗어난 자산만 리밸런싱하는 코드로 수정해줘."
#  ④ "영구포트폴리오 리밸런싱 시 예상 수수료와 양도소득세 계산하는 코드 추가해줘."
#     ※ 국내 상장 해외·원자재·채권 ETF는 매매차익에 '배당소득세'(15.4%)가 붙는다(양도소득세 아님).
#       세율·과세 방식·계좌(ISA·연금)별 차이는 바뀔 수 있으니 실행 전에 확인한다. 아래 세금은 '대략'이다.
#
# 공통 뼈대: 1) 잔고 조회(t0424) 2) 목표 비중 3) 현재 비중 비교 4) 차이만큼 사고팔 수량 계산
# 실행: python permanent_rebalance.py
# 저장소 코드는 계획표까지만 보여 준다. 주문하지 않는다. ETF는 책 실습용 예시다.
import math
import sys

import pandas as pd

import _path  # noqa: F401
from disclaimer import 계산예시
from get_holdings import get_holdings
from get_price import get_quote

허용폭 = 0.05          # 목표 비중에서 ±5%p 넘게 벗어난 자산만 조정
수수료율 = 0.00015      # 0.015%
세율 = 0.154            # 매매차익 배당소득세 (대략)


def plan(목표: pd.DataFrame, 보유: dict, 예수금: float, 가격: dict, 허용폭: float = 허용폭) -> pd.DataFrame:
    """목표: 종목코드/종목명/목표비중(%) 표, 보유: {코드: {수량, 평균단가}}, 가격: {코드: 현재가}"""
    평가 = {c: 보유.get(c, {}).get("수량", 0) * 가격[c] for c in 목표["종목코드"]}
    총자산 = sum(평가.values()) + 예수금
    rows = []
    for r in 목표.itertuples():
        c = r.종목코드
        현재비중 = 평가[c] / 총자산 if 총자산 else 0
        목표비중 = r.목표비중 / 100
        차이금액 = 총자산 * 목표비중 - 평가[c]
        수량 = math.floor(abs(차이금액) / 가격[c]) if 가격[c] else 0
        조정 = abs(현재비중 - 목표비중) >= 허용폭 - 1e-9 and 수량 > 0      # 소수점 오차 보정
        구분 = ("매수" if 차이금액 > 0 else "매도") if 조정 else "유지"
        금액 = 수량 * 가격[c] if 조정 else 0
        평단 = 보유.get(c, {}).get("평균단가", 가격[c])
        세금 = max((가격[c] - 평단) * 수량, 0) * 세율 if 구분 == "매도" else 0
        rows.append({"종목코드": c, "종목명": r.종목명, "현재비중(%)": round(현재비중 * 100, 1),
                     "목표비중(%)": r.목표비중, "구분": 구분, "수량": 수량 if 조정 else 0,
                     "예상금액": round(금액), "예상수수료": round(금액 * 수수료율), "예상세금": round(세금)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    목표 = pd.read_csv("target_weights.csv", dtype={"종목코드": str})
    h = get_holdings()
    if not h:
        sys.exit("잔고 조회 실패")
    보유 = {x["종목코드"]: {"수량": x["잔고수량"], "평균단가": x["평균단가"]} for x in h["보유종목"]}
    가격 = {c: (get_quote(c) or {}).get("현재가", 0) for c in 목표["종목코드"]}
    못받음 = [c for c, p in 가격.items() if not p]
    if 못받음:
        sys.exit(f"현재가를 받지 못한 종목이 있다: {', '.join(못받음)}. 계획을 세우지 않았다.")
    예수금 = h["추정D2예수금"]          # 이틀 뒤 결제까지 반영한 예수금
    표 = plan(목표, 보유, 예수금, 가격)
    print(표.to_string(index=False))
    print(f"\n예수금 {예수금:,.0f}원 / 예상 수수료 {표['예상수수료'].sum():,}원 / 예상 세금 {표['예상세금'].sum():,}원")
    if (표["구분"] == "유지").all():
        sys.exit("모든 자산이 허용 범위 안이다. 오늘은 할 일 없음.")
    print(계산예시)
