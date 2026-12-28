# Chapter 6 절 08 — 메인 실행 파일
# 프롬프트: "자동매매 시스템 메인 실행 파일 만들어줘. 순서는 이래. 1) 토큰 발급, 2) 장 시작 대기, 3) 전략 엔진 실행, 4) 장 마감 시 종료.
#           기존에 만들 파일들 불러다 써줘"
# Chapter 9 절 03: "매수·매도 판단과 주문 결과, 에러를 시간과 함께 trading.log 파일로 남기게 로깅 코드 넣어줘."
# Chapter 9 절 04: "try-except로 에러 잡아서 텔레그램 알림 보내는 코드 추가해줘. 에러 메시지랑 발생 시각 포함해서."
# Chapter 8 절 07: "이 값들이 로그에 찍히게 main.py에 로깅 코드 넣어줘."
#   → 토큰 발급 / 시세 수신 / 조건 닿음 / ERROR / 텔레그램 전송 시각을 trading.log에 남긴다.
# 저장소의 엔진은 주문하지 않는다. 조건에 닿았는지만 로그에 남긴다.
#
# 실행: python main.py
# 공휴일은 따로 거르지 않는다. 필요하면 휴장일 목록을 넣자.
import logging
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import config
import running
from disclaimer import 고지, 빈_관심종목, 엔진안내
from get_token import get_token
from notify import send_message
from strategy_envelope import 매수허용
from strategy_pullback import load_watchlist, run_strategy

HERE = Path(__file__).resolve().parent
로그_남길곳 = [logging.FileHandler(HERE / "trading.log", encoding="utf-8")]
if sys.stderr and sys.stderr.isatty():               # 터미널에서 직접 켰을 때만 화면에도 찍는다.
    로그_남길곳.append(logging.StreamHandler())       # 서버는 화면 출력도 trading.log에 붙이므로, 둘 다 켜면 두 줄씩 쌓인다
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=로그_남길곳,
)
log = logging.getLogger("trading")


def 장_시작_대기():
    while datetime.now().strftime("%H:%M") < config.MARKET_OPEN:
        time.sleep(20)


def main():
    log.info(고지)
    log.warning(엔진안내)
    if datetime.now().weekday() >= 5:
        log.info("주말이라 쉰다.")
        return
    if load_watchlist().empty:
        log.warning(빈_관심종목 + " (trading/watchlist.csv · 예시는 watchlist_example.csv)")
        return
    if not running.잠그기():                              # 두 개를 켜지 않게 막는다
        안내 = "조건 지켜보기가 이미 켜져 있다. 새로 시작하지 않는다."
        log.error(안내)
        send_message(안내)
        return
    토큰 = get_token()                                    # 1) 토큰 발급
    log.info("토큰 발급 완료")                             # 운영 카드: 오늘 토큰 발급 시각
    send_message(f"조건 지켜보기 시작 — {엔진안내}")
    장_시작_대기()                                         # 2) 장 시작 대기
    run_strategy(토큰, 매수허용=매수허용)                  # 3) 전략 실행 — 장 마감까지 이 안에서 돈다
    log.info("장 마감. 조건 지켜보기 종료.")                # 4) 장 마감
    send_message("장 마감. 조건 지켜보기 종료.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        시각 = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.error(traceback.format_exc())
        send_message(f"[에러] {시각}\n{type(e).__name__}: {e}")
        raise                                              # systemd가 재시작하도록 비정상 종료
