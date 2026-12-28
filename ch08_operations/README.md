# Chapter 8 — 운영과 문제 해결

Chapter 8의 프롬프트는 대부분 '이미 만든 코드에 추가'하는 것이라, 해당 파일 안에 들어가 있다.

| 프롬프트 | 들어간 곳 |
|---|---|
| 웹소켓 끊기면 자동 재연결 | `trading/realtime_price.py` |
| API 응답이 빈 값·None이면 건너뛰기 | `trading/ls_api.py` (`call()`이 None을 돌려주고, 부르는 쪽에서 건너뜀) |
| 타임아웃 5초 + 텔레그램 알림 | `trading/ls_api.py` |
| 수수료 0.015% · 거래세 0.20% 반영 | `ch05_python_basics/backtest_ma5.py` (`--cost`), 이 폴더의 `backtest_in_out_sample.py` |
| In-Sample / Out-of-Sample | `backtest_in_out_sample.py` |
| 일일 손실 한도(시드 −2%) | `trading/strategy_pullback.py` + `trading/config.py`의 `DAILY_LOSS_LIMIT_PCT`. 닿으면 매수 조건을 적지 않는다 |
| 비상 전량 청산 | 저장소에 없음(직접 만든다) |

## 코드를 만드는 게 아니라 '분석'을 시키는 프롬프트

아래는 결과물이 코드가 아니라 AI의 답변이다. 로그나 매매 기록을 붙여 넣고 물어본다.

- "자동매매 시스템 에러 로그야. 어떤 문제가 있는지 분석하고 해결 방법 알려줘. [로그 붙여넣기]"
- "백테스트 코드에서 look-ahead bias가 있는지 확인해줘. 신호 계산 시점과 주문 시점이 분리돼 있는지 봐줘."
  → 이 저장소의 백테스트는 '오늘 종가로 신호 → 다음 날 시가에 주문'으로 분리해 두었다. 이평선도 전날까지 종가로만 계산한다.
- "이번 달 매매 로그야. 매수조건별 승률, 평균 수익률, 최대 손실, 거래 비용 분석해줘. [trade_log.csv 붙여넣기]"
