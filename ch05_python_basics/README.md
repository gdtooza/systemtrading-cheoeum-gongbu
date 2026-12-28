# Chapter 5 — 트레이딩에 꼭 필요한 파이썬 기초

> 학습용 예제다. 종목과 숫자는 책 실습용 예시이고 매수·매도 추천이 아니다. 자세한 내용은 [면책고지.md](../면책고지.md).

증권사 계좌 없이 야후 파이낸스(yfinance) 데이터로만 돈다. 이 폴더 안에서 순서대로 실행한다.

```
cd ch05_python_basics
python hello.py
```

| 절 | 파일 | 하는 일 |
|---|---|---|
| 01 개발환경 | `hello.py` | 삼성전자 최근 5일 종가 출력 — 환경이 제대로 깔렸는지 확인 |
| 02 CSV | `watchlist.csv` | 관심종목 표 (종목코드, 매수조건, 목표수익률, 손절률, 매수·매도상태) |
| | `read_watchlist.py` | watchlist.csv 읽어서 출력 |
| | `filter_watchlist.py` | 매수조건 '7일선' + 매수상태 '대기'만 고르기 |
| | `trade_log.csv` | 매매 기록 표 (샘플 2건) |
| | `analyze_trade_log.py` | 전략별 승률·손익비·기대값 |
| 03 if문 | `signal_breakout.py` | 20일 고가 돌파 → 매수 신호 |
| | `signal_below_ma7.py` | 7일선 아래로 내려옴 → 매수 신호 |
| 04 지표 | `ma.py` / `envelope.py` / `bollinger.py` | 이동평균, 엔벨롭(20,6), 볼린저밴드(20,2) |
| 05 pandas | `month_data.py` | 한 달 종가·거래량 |
| | `watchlist_ma.py` | 관심종목 전체의 5일·20일선, 골든크로스 종목 고르기 |
| 06 백테스트 | `backtest_ma5.py` | 5일선 돌파 다음 날 시가 매수·종가 매도. 승률·기대값·MDD·수익 곡선 |

본문의 Backtesting.py 실습은 파일로 싣지 않았다. 라이브러리의 라이선스(AGPL-3.0) 때문이다. 책의 프롬프트로 직접 만들어 본다.

`watchlist.csv`, `trade_log.csv`와 코드에 나오는 종목(삼성전자 등)은 책 실습용 **예시**다. 매수·매도 추천이 아니다.

**팁**

- 종목코드는 문자열로 읽는다(`dtype={"종목코드": str}`). 숫자로 읽으면 005930이 5930이 된다.
- 코스피는 `.KS`, 코스닥은 `.KQ`를 붙인다.
- `backtest_ma5.py --cost` 로 돌리면 수수료 0.015%·거래세 0.20%가 반영된다(Chapter 8 절 04).
- 데이터가 빈 값으로 오면: yfinance 업그레이드 → 1~2분 뒤 다시 → 티커 접미사 확인 (본문 Q&A).
