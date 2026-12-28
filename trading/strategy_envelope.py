# Chapter 7 사례 ② — 엔벨롭 하단 매수 전략
# 프롬프트: "20일 이평선 기준 엔벨롭 하단(20% 부근 아래) 터치 시 매수하는 전략 코드 짜줘. 보유종목 중복 매수 방지 포함해서."
# 부록 D 58번(변형): "매수 조건에 코스피 지수가 전일 대비 2% 이상 하락한 날은 매수하지 않는 조건 추가해줘."
#
# 저장소의 엔진은 주문하지 않는다. 조건에 닿았는지만 로그에 남긴다.
# 전략마다 파일을 따로 둔다(Chapter 6 절 06). 엔진은 strategy_pullback.py를 그대로 쓰고,
# watchlist.csv에서 매수기준이 '엔벨롭 하단'인 종목만 맡는다. main.py를 켜면 이 종목들도 함께 도니, 둘을 같이 켜지 않는다.
# 기준선 = 전날까지 '기간'일 종가 평균 × (1 − 엔벨롭 폭), 부근 = × (1 + config.MA_TOUCH_BAND)
import logging

import config
from ls_api import call
from strategy_pullback import run_strategy, 엔벨롭하단


def kospi_change_pct() -> float | None:
    """코스피 지수 전일 대비 등락률(%) — t1511 업종현재가, 업종코드 001."""
    data = call("/indtp/market-data", "t1511", {"t1511InBlock": {"upcode": "001"}})
    out = (data or {}).get("t1511OutBlock")
    return float(out["diffjisu"]) if out else None


def 매수허용() -> bool:
    if config.KOSPI_DROP_FILTER_PCT is None:
        return True
    chg = kospi_change_pct()
    return chg is None or chg > config.KOSPI_DROP_FILTER_PCT


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_strategy(rows=lambda wl: wl["매수기준"] == 엔벨롭하단, 전략명="엔벨롭", 매수허용=매수허용)
