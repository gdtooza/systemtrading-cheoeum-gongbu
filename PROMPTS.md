# 프롬프트 ↔ 코드 지도

원고 본문에 나오는 프롬프트와, 그 프롬프트로 만들어지는 이 저장소의 파일을 순서대로 짝지었다.

> 프롬프트는 책 원문 그대로다. 저장소 코드에는 **주문 기능이 없다.** 엔진은 조건에 닿으면 로그만 남기고, 리밸런싱과 SCHD 재투자는 계획표와 수량 계산까지만 한다. 주문 프롬프트는 파일 칸에 '저장소에 없음(직접 만든다)'이라고 적었다. 직접 만들 때는 모의투자용 앱키로 먼저 확인한다.
`trading/watchlist.csv`의 칸은 프롬프트와 조금 다르다. 매수조건·단기이평·장기이평 대신 매수기준(이평선/엔벨롭 하단)·기간·엔벨롭폭을 쓴다. 7일선 말고 원하는 기간을 넣을 수 있게 하려고 바꿨다.
'같은 파일에 추가'는 앞 프롬프트로 만든 코드에 이어서 시킨 것이라 한 파일에 합쳐 두었다는 뜻이다.

| # | 챕터 | 절 | 프롬프트 (앞부분) | 파일 | 비고 |
|---|---|---|---|---|---|
| 1 | Ch4 | 01. 바이브코딩이란 무엇인가 | "파이썬으로 7일 이평선 눌림 매수 전략 짜줘. 키움 REST API 연결해서 실제 주문까지 넣어줘." 이렇게 말하면 AI가 … | `—` | 설명용 예시 (Ch6 strategy_pullback.py — 저장소 코드는 조건 로그까지) |
| 2 | Ch4 | 03. AI에게 잘 묻는 법 —  | "LS증권 REST API로 현재가 조회하는 코드 짜줘"보다 실제 API 명세를 함께 주는 게 훨씬 정확하다. AI가 명세를 … | `—` | 설명용 예시 (trading/get_price.py) |
| 3 | Ch4 | 03. AI에게 잘 묻는 법 —  | "자동매매 만들어줘"는 너무 넓다. "5일 이동평균선이 20일을 위로 돌파하면 시장가로 매수하고, 매수가 대비 3% 하락하면 … | `ch04_examples/ma_cross_stoploss.py` | 예시 조건을 신호 코드로 |
| 4 | Ch5 | 01. 개발환경 한 번에 세팅하기 | "yfinance로 삼성전자 최근 5일 종가를 가져와서 출력하는 코드 짜줘. 파일명은 hello.py로 저장해줘" | `ch05_python_basics/hello.py` |  |
| 5 | Ch5 | 02. 관심종목과 매매 대상 관리 | "관심종목 관리용 CSV 파일 만들어줘(파일명은 watchlist.csv). 컬럼은 종목코드, 종목명, 매수조건, 목표수익률,… | `ch05_python_basics/watchlist.csv` |  |
| 6 | Ch5 | 02. 관심종목과 매매 대상 관리 | "watchlist.csv를 pandas로 읽어서 출력하는 코드 짜줘." | `ch05_python_basics/read_watchlist.py` |  |
| 7 | Ch5 | 02. 관심종목과 매매 대상 관리 | "watchlist.csv에서 매수조건이 '7일선'이고 매수상태가 대기 중인 종목만 골라서 출력하는 코드 짜줘." | `ch05_python_basics/filter_watchlist.py` |  |
| 8 | Ch5 | 02. 관심종목과 매매 대상 관리 | "매매 기록 저장용 CSV 만들어줘(파일명은 trade_log.csv). 컬럼은 날짜, 종목코드, 종목명, 매수가, 매도가, … | `ch05_python_basics/trade_log.csv` |  |
| 9 | Ch5 | 02. 관심종목과 매매 대상 관리 | "trade_log.csv를 분석해서 전략별 승률, 손익비(평균수익/평균손실), 기대값을 구해줘. 그리고 기대값이 가장 높은 … | `ch05_python_basics/analyze_trade_log.py` |  |
| 10 | Ch5 | 03. if문만 알면 된다 | "현재가가 최근 20일 고가를 돌파하면 매수 신호를 출력하는 코드 짜줘. yfinance로 데이터 받아와." | `ch05_python_basics/signal_breakout.py` |  |
| 11 | Ch5 | 03. if문만 알면 된다 | "현재가가 7일 이동평균선 보다 하락했을 때 매수 신호를 출력하는 코드 짜줘. yfinance로 삼성전자 데이터 받아와." | `ch05_python_basics/signal_below_ma7.py` |  |
| 12 | Ch5 | 04. 산수만 할 줄 알면 만들  | "yfinance로 삼성전자 3개월 데이터 받아서 5일, 20일 이동평균선 계산하고 출력하는 코드 짜줘." | `ch05_python_basics/ma.py` |  |
| 13 | Ch5 | 04. 산수만 할 줄 알면 만들  | "yfinance로 삼성전자 3개월 데이터 받아서 20일 이동평균선과 엔벨롭 상단·하단(6%)을 계산하고 출력하는 코드 짜줘.… | `ch05_python_basics/envelope.py` |  |
| 14 | Ch5 | 04. 산수만 할 줄 알면 만들  | "yfinance로 삼성전자 3개월 데이터 받아서 볼린저밴드 상단·중간·하단 계산하고 출력하는 코드 짜줘. 기간은 20일, 표… | `ch05_python_basics/bollinger.py` |  |
| 15 | Ch5 | 05. 데이터 가져오기 — pan | "yfinance로 삼성전자 한 달 데이터 받아서 pandas DataFrame으로 만들고, 종가와 거래량만 출력하는 코드 짜… | `ch05_python_basics/month_data.py` |  |
| 16 | Ch5 | 05. 데이터 가져오기 — pan | "watchlist.csv에서 종목코드 목록을 읽어서, 각 종목의 한 달 데이터를 yfinance로 받아오고, 오늘의 5일·2… | `ch05_python_basics/watchlist_ma.py` |  |
| 17 | Ch5 | 05. 데이터 가져오기 — pan | "위 코드에서 5일이평이 20일이평을 위로 돌파한 종목만 골라서 출력하는 조건 추가해줘." | `ch05_python_basics/watchlist_ma.py` | 같은 파일에 추가 |
| 18 | Ch5 | 06. 백테스트 직접 만들기 —  | "yfinance로 삼성전자 최근 3년 일봉 데이터 받아서 아래 전략을 백테스트하는 코드 짜줘. 규칙: 종가가 5일 이동평균선… | `ch05_python_basics/backtest_ma5.py` |  |
| 19 | Ch5 | 06. 백테스트 직접 만들기 —  | "위 백테스트에 기대값과 MDD(최대낙폭)도 계산해서 같이 출력해줘." | `ch05_python_basics/backtest_ma5.py` | 같은 파일에 추가 |
| 20 | Ch5 | 06. 백테스트 직접 만들기 —  | "위 백테스트 결과로 누적 수익 곡선을 그래프로 그려줘." | `ch05_python_basics/backtest_ma5.py` | 같은 파일에 추가 |
| 21 | Ch5 | 06. 백테스트 직접 만들기 —  | "Backtesting.py로 5일 이평선 돌파 전략을 백테스트하는 코드 짜줘. yfinance로 삼성전자 3년 데이터 받아서… | 저장소에 없음(라이선스) | Backtesting.py는 AGPL-3.0이라 싣지 않았다. 프롬프트로 직접 만들어 본다 |
| 22 | Ch6 | 03. 실시간 시세 가져오기 | ".env 파일에 있는 LS_APP_KEY 랑 LS_APP_SECRET 써서 LS증권 액세스 토큰 발급하는 get_token(… | `trading/get_token.py` |  |
| 23 | Ch6 | 03. 실시간 시세 가져오기 | "LS증권 REST API로 삼성전자(005930) 현재가 조회하는 코드 짜줘. 토큰은 앞에서 발급한 거 쓰고. API 명세는… | `trading/get_price.py` |  |
| 24 | Ch6 | 03. 실시간 시세 가져오기 | "위 코드를 get_current_price(종목코드) 함수로 만들어줘. 현재가만 숫자로 리턴하게. 파일명은 get_price… | `trading/get_price.py` |  |
| 25 | Ch6 | 03. 실시간 시세 가져오기 | "watchlist.csv 종목코드를 읽어서, 현재가를 반복 조회하는 루프를 짜줘. 종목마다 1초 쉬어." | `trading/poll_prices.py` |  |
| 26 | Ch6 | 03. 실시간 시세 가져오기 | "LS증권 웹소켓으로 삼성전자 실시간 시세 받아오는 코드 짜줘. TR은 US3이고, 종목코드는 U005930 뒤에 공백 3자리… | `trading/realtime_price.py` |  |
| 27 | Ch6 | 04. 잔고·보유종목 조회하기 | "LS증권 REST API로 주식 잔고 조회하는 get_holdings() 함수 만들어줘. TR은 t0424야. 응답에서 추정… | `trading/get_holdings.py` |  |
| 28 | Ch6 | 04. 잔고·보유종목 조회하기 | "t0424 잔고 조회 결과에서 특정 종목의 실제 보유수량(janqty)을 가져오고, 그 수량만큼 전량 매도 주문을 내는 함수… | 저장소에 없음(직접 만든다) |  |
| 29 | Ch6 | 05. 주문 넣고 체결 확인하기 | "LS증권 REST API로 주식 매수 주문 넣는 buy_order(종목코드, 수량, 가격) 함수와 매도 주문 넣는 sell_… | 저장소에 없음(직접 만든다) |  |
| 30 | Ch6 | 05. 주문 넣고 체결 확인하기 | "주문 넣은 후 일정 시간이 지나도 미체결이면 취소 주문 넣는 코드 짜줘." | 저장소에 없음(직접 만든다) |  |
| 31 | Ch6 | 06. 전략 엔진 코딩하기 | "눌림 전략 엔진의 run_strategy(토큰) 함수 짜줘. 현재가가 7일 이평선까지 내려오면 매수, 매수가 대비 4% 오르… | `trading/strategy_pullback.py` | 조건에 닿으면 로그만 남긴다. 주문·매매 기록은 직접 만든다 |
| 32 | Ch6 | 06. 전략 엔진 코딩하기 | "앞서 만든 strategy_pullback.py를 수정해줘. 코드 안에 하드코딩된 이평선 기간과 익절/손절률을 제거하고, w… | `trading/strategy_pullback.py + watchlist.csv` | 숫자를 CSV로 |
| 33 | Ch6 | 06. 전략 엔진 코딩하기 | "이평 기간·익절·손절뿐 아니라 **종목별 투입 금액(비중)**도 watchlist.csv에서 읽어 종목마다 다르게 주문이 들… | `trading/strategy_pullback.py + config.py` | 투입금액으로 수량만 계산한다 |
| 34 | Ch6 | 06. 전략 엔진 코딩하기 | "trade_log.csv에서 전략별 승률, 평균 수익률, 기대값 계산해줘." | `trading/strategy_report.py` |  |
| 35 | Ch6 | 07. 나만의 화면(UI) 만들기 | "Streamlit으로 자동매매 대시보드 만들어줘. 화면 구성은 이래. 상단에 '자동매매 시스템'이라는 제목과 현재 시각 표시… | `trading/dashboard.py`(입구) + `trading/pages/계좌.py` | 버튼 이름은 '조건 지켜보기 시작·중지' |
| 36 | Ch6 | 07. 나만의 화면(UI) 만들기 | "Streamlit 대시보드에 잔고 섹션 추가해줘. t0424 응답에서 추정순자산, 평가금액, 평가손익을 숫자로 크게 표시해줘… | `trading/pages/계좌.py` | 같은 파일에 추가 |
| 37 | Ch6 | 07. 나만의 화면(UI) 만들기 | "보유종목 섹션 추가해줘. 종목명, 잔고수량, 평균단가, 현재가, 수익률을 표로 보여줘. 수익률 플러스는 빨간색, 마이너스는 … | `trading/pages/계좌.py` | 같은 파일에 추가 |
| 38 | Ch6 | 07. 나만의 화면(UI) 만들기 | "오늘 매매 현황 섹션 추가해줘. trade_log.csv에서 오늘 날짜 기록만 읽어서 표로 보여줘. 하단에 오늘 총 수익금 … | `trading/pages/계좌.py` | 같은 파일에 추가 |
| 39 | Ch6 | 07. 나만의 화면(UI) 만들기 | "매매 대상 관리 섹션도 추가해줘. watchlist.csv를 표로 보여주고, 종목 추가·삭제와 매수상태(대기/보유) 변경을 … | `trading/pages/계좌.py` | 상태만 고친다. 종목 추가·삭제는 `trading/pages/관심종목.py` |
| 40 | Ch6 | 08. 종합 — 내 첫 자동매매  | "자동매매 시스템 메인 실행 파일 만들어줘. 순서는 이래. 1) 토큰 발급, 2) 장 시작 대기, 3) 전략 엔진 실행, 4)… | `trading/main.py` |  |
| 41 | Ch9 | 02. 24시간 자동 실행 설정하 | "systemd 타이머로 평일 8시에 trading 서비스 시작하고, 20시에 중지하는 설정 만들어줘." | `ch09_server/trading-start.timer 외 2개` |  |
| 42 | Ch9 | 03. 서버 모니터링과 알림 설정 | "텔레그램 봇으로 메시지 보내는 함수 만들어줘. .env에 넣어둔 TELEGRAM_TOKEN과 TELEGRAM_CHAT_ID를… | `trading/notify.py` |  |
| 43 | Ch9 | 03. 서버 모니터링과 알림 설정 | "매수 주문 성공하면 텔레그램으로 종목명, 수량, 가격, 전략명 알림 보내는 코드 추가해줘." | 저장소에 없음(직접 만든다) | 엔진은 주문하지 않고 로그만 남긴다 |
| 44 | Ch9 | 03. 서버 모니터링과 알림 설정 | "try-except로 에러 잡아서 텔레그램 알림 보내는 코드 추가해줘. 에러 메시지랑 발생 시각 포함해서." | `trading/main.py` | 에러 시 텔레그램 |
| 45 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | “S&P500을 대상으로 조엘의 마법공식(이익수익률·자본수익률) 순위를 매기는 파이썬 코드를 작성해줘. 금융·유틸리티는 제외하… | `ch07_strategies/magic_screen_sp500.py` | 결과 파일 magic_ranking.csv |
| 46 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "올해 명단(magic_ranking.csv)과 지금 보유 종목을 비교해서, 명단에서 빠진 종목은 팔고 새로 들어온 종목은 사… | `ch07_strategies/magic_rebalance.py` | + ls_overseas.py. 계획표까지 |
| 47 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "판 돈이랑 예수금을 합쳐서 새 종목을 같은 금액씩 사게 해줘." | `ch07_strategies/magic_rebalance.py` | 같은 파일에 추가 (수량 계산만) |
| 48 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "주문 전에 팔 종목, 살 종목, 그대로 둘 종목을 표로 보여주고, y를 눌러야 주문이 나가게 해줘." | `ch07_strategies/magic_rebalance.py` | 표까지만 보여준다. 주문은 직접 만든다 |
| 49 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "영구포트폴리오 리밸런싱 코드 짜줘. 현재 잔고에서 각 ETF 비중을 계산하고, 25%에서 벗어난 자산을 매수·매도해서 균형 … | `ch07_strategies/permanent_rebalance.py + target_weights.csv` | 계획표까지. ETF는 예시 |
| 50 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "매도 주문 먼저 체결 확인하고 나서 매수 주문 넣는 순서로 짜줘." | 저장소에 없음(직접 만든다) |  |
| 51 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "목표 비중에서 5% 이상 벗어난 자산만 리밸런싱하는 코드로 수정해줘." | `ch07_strategies/permanent_rebalance.py` | 같은 파일에 추가 (계획표에 표시) |
| 52 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "영구포트폴리오 리밸런싱 시 예상 수수료와 양도소득세 계산하는 코드 추가해줘." | `ch07_strategies/permanent_rebalance.py` | 세금은 배당소득세 15.4%로 대략 계산 — 아래 참고 |
| 53 | Ch7 | 02. 사례 ② 눌림매매 | "특정 종목에서 7일 이평선과 15일 이평선 중 지지선 역할을 더 잘 하는 쪽이 어느 건지 백테스트로 확인하는 코드 짜줘. y… | `ch07_strategies/ma_support_backtest.py` |  |
| 54 | Ch7 | 02. 사례 ② 눌림매매 | "20일 이평선 기준 엔벨롭 하단(20% 부근 아래) 터치 시 매수하는 전략 코드 짜줘. 보유종목 중복 매수 방지 포함해서." | `trading/strategy_envelope.py` | 엔진은 strategy_pullback.py 공유 |
| 55 | Ch7 | 02. 사례 ② 눌림매매 | "관심종목 CSV(종목코드, 종목명, 매수전략)를 읽어서, 종목마다 LS증권 API(t8451, 일봉)로 최근 150일 일봉을… | `ch07_strategies/buy_targets.py` |  |
| 56 | Ch7 | 01. 사례 ① 거래대금 상위 종 | "오늘 코스피·코스닥 전체 종목에서 거래대금 상위 100개 뽑고, 거래대금 순위대로 정렬하고, 관리종목 제외하는 스크리닝 코… | `trading/screener.py` (명령줄: `ch07_strategies/screen_volume_leaders.py`) |  |
| 57 | Ch7 | 01. 사례 ① 거래대금 상위 종 | "아래 LS증권 t1463(거래대금 상위) 문서를 보고, 코스피·코스닥 거래대금 상위 100종목을 받아 오는 코드 짜줘. 관리종목은 빼고 거래대금 순위… | `trading/screener.py` (명령줄: `ch07_strategies/screen_volume_leaders.py`) | 시장 옵션 |
| 58 | Ch7 | 02. 사례 ② 눌림매매 | "매수 후 수익 4%에 도달하면 보유 수량의 70%를 매도, 9%에서 남은 30%를 매도. 즉 70·30으로… | `trading/exit_split.py` | config.USE_SPLIT_EXIT=True. 조건과 수량 계산만 |
| 59 | Ch7 | 03. 사례 ③ 고배당주 자동 재 | "예수금이 어제보다 최소재투자금액 이상 늘어나 있으면(배당 입금) 그 금액으로 SCHD를 추가 매수하는 코드 짜줘. 어제 예수… | `ch07_strategies/schd_reinvest.py` | 수량 계산까지 |
| 60 | Ch7 | 03. 사례 ③ 고배당주 자동 재 | "공공데이터포털 '금융위원회 주식배당정보' API(GetStocDiviInfoService_V2)로 특정 회사의 배당기준일, … | `ch07_strategies/dividend_kr.py` | 엔드포인트·변수명은 활용가이드로 확인 |
| 61 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "미국 상장 종목 중 시가총액 5억 달러 이상, 금융주·유틸리티·부동산 제외한 종목 리스트를 CSV로 뽑아줘. NYSE, NA… | `ch07_strategies/us_universe.py` |  |
| 62 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "애플(AAPL)의 최근 3개년 손익계산서와 재무상태표에서 EBIT, 자본투하(Invested Capital), 순유형자산을 … | `ch07_strategies/get_financials.py` |  |
| 63 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "magic_universe.csv에서 티커를 하나씩 읽어서, get_financials(티커)로 재무를 받아 저장하는 코드 … | `ch07_strategies/magic_collect.py` |  |
| 64 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "magic_financials.csv에서 두 가지 지표를 계산해줘. ①ROIC = EBIT ÷ 자본투하. ②Earning Y… | `ch07_strategies/magic_rank.py` |  |
| 65 | Ch7 | 04. 사례 ④ 퀀트 리밸런싱 | "magic_ranking.csv의 상위 30개 종목을 균등 비중으로 매수하는 코드 짜줘. LS증권 REST API 사용. 이… | `ch07_strategies/magic_buy.py` | 수량 계산까지 |
| 66 | Ch7 | 06. 사례들을 조합해 나만의 포 | "trade_log.csv에서 이번 달 전략별 매매 횟수, 승률, 평균 수익률, 총 수익금 계산해서 월간 리포트 만들어줘." | `ch07_strategies/monthly_report.py` |  |
| 67 | Ch8 | 02. 오류가 나면 — 상황별 해 | "웹소켓 연결이 끊겼을 때 자동으로 재연결하는 코드 추가해줘." | `trading/realtime_price.py` | 재연결 루프 |
| 68 | Ch8 | 02. 오류가 나면 — 상황별 해 | "API 응답이 빈 값이거나 None일 때 에러 없이 건너뛰는 예외 처리 추가해줘." | `trading/ls_api.py` |  |
| 69 | Ch8 | 02. 오류가 나면 — 상황별 해 | "API 요청에 타임아웃 5초 설정하고, 타임아웃 시 텔레그램 알림 보내는 코드 추가해줘." | `trading/ls_api.py` |  |
| 70 | Ch8 | 03. 백테스트와 실전이 다른 이 | "백테스트 코드에 매수·매도 수수료 0.015%, 매도 시 증권거래세 0.20% 반영해줘." | `ch05_python_basics/backtest_ma5.py (--cost)` | ch08의 IS/OOS에도 적용 |
| 71 | Ch8 | 04. 과최적화의 함정을 피하는  | "백테스트 기간을 In-Sample(2020~2023)과 Out-of-Sample(2024~2025)로 나눠서 각각 결과를 보… | `ch08_operations/backtest_in_out_sample.py` |  |
| 72 | Ch8 | 08. 안전장치 — 자동매매의 비 | "오늘 실현손익이 시드의 -2%에 도달하면 신규 매수를 중단하고, 텔레그램으로 알림 보낸 뒤 전략 루프를 종료하는 코드 추가해… | `trading/strategy_pullback.py + config.py` | DAILY_LOSS_LIMIT_PCT. 닿으면 매수 조건을 적지 않는다 |
| 73 | Ch8 | 08. 안전장치 — 자동매매의 비 | "보유 종목 전체를 시장가로 매도하는 비상 청산 스크립트 만들어줘. 실행 전에 y를 입력받아 한 번 확인하고, 청산 결과를 텔… | 저장소에 없음(직접 만든다) |  |
| 74 | Ch10 | 04. 이 시대 개인투자자에게 A | "이평선 이하로 오면 매수하는 코드 짜줘." AI가 만든다. "에러가 났어." AI가 고친다. "이 전략 백테스트해줘." AI… | `—` | 맺음말 속 예시 |

## 본문 문장 속 프롬프트 (따옴표 블록이 아닌 것)

| 위치 | 프롬프트 | 파일 |
|---|---|---|
| Ch6 절 08 | "아무 종목이나 1주 매수하고 바로 매도하는 테스트 코드 짜줘" | 저장소에 없음(직접 만든다) |
| Ch9 절 02 | "매수·매도 판단과 주문 결과, 에러를 시간과 함께 trading.log 파일로 남기게 로깅 코드 넣어줘." | `trading/main.py` |
| Ch2 절 06 · Ch8 절 06 | "너는 전문 계좌 분석관이야 …" (매매 로그 분석) | 코드 아님 — AI에게 trade_log.csv를 붙여 넣고 묻는다 |

## 부록 D에만 있는 프롬프트

| 부록 D | 프롬프트 | 파일 |
|---|---|---|
| 45 | 서버에 파이썬·venv 설치 명령어 | `ch09_server/setup_venv.sh` |
| 46 | 크론탭으로 평일 8시 실행·20시 종료 | `ch09_server/crontab.txt` |
| 44, 47, 52 | GCP VM 만들기·systemd 등록 방법·예산 알림 | 안내형 — `ch09_server/README.md` 참고 |
| 65 | 코스피 −2% 이상 하락한 날 매수 안 함 | `trading/strategy_envelope.py` (`config.KOSPI_DROP_FILTER_PCT`) |
| 70 | SCHD 5년 배당 증가 확인 | `ch07_strategies/schd_dividend_history.py` |
| 72 | FinanceDataReader로 KRX 종목 목록 | `ch07_strategies/krx_list.py` |
| 73 | OpenDartReader로 3개년 재무 | `ch07_strategies/dart_financials.py` |
| 74 | KRX 전체 돌며 growth_screener.csv | `ch07_strategies/growth_screener.py` |
| 79, 81, 83 | 에러 로그 분석 · look-ahead 점검 · 월간 매매 로그 분석 | 분석형 — `ch08_operations/README.md` 참고 |
| 86 | 일목 기준선·ATR까지 넣은 buy_targets | `ch07_strategies/buy_targets.py`에 지표 한 줄씩 추가 |

## 웹 화면 보강 (원고 20261021 추가분)

| 위치 | 프롬프트 | 파일 |
|---|---|---|
| Ch9 절 03 | "dashboard.py를 서버에서 항상 켜져 있게 systemd 서비스로 등록하는 설정 만들어줘. 포트는 8501." | `ch09_server/dashboard.service` |
| Ch9 절 03 | "서버에서는 대시보드의 매매 시작·중지 버튼이 subprocess 대신 systemctl로 trading 서비스를 켜고 끄게 바꿔줘. 상태 표시도 systemctl is-active로." | `trading/pages/계좌.py` (`RUN_MODE=server`) + `ch09_server/sudoers_trading.txt` |
| Ch9 절 03 | "Streamlit 대시보드 첫 화면에 비밀번호 입력창을 붙여줘. 비밀번호는 .env의 DASHBOARD_PASSWORD에서 읽고, 맞아야 나머지 화면이 보이게 해줘." | `trading/auth.py` |
| Ch9 절 03 | "GCP 서버의 8501 포트를 SSH 터널로 내 PC에서 여는 명령어 알려줘." | `ch09_server/ssh_tunnel.md` (안내형) |
| Ch7 사례 ① | "Streamlit 대시보드에 '스크리닝' 페이지를 추가해줘. … 체크한 종목을 '관심종목에 추가' 버튼으로 watchlist.csv에 넣게 해줘." | `trading/pages/1_스크리닝.py` (종목만 넣고 숫자는 빈칸) |
| Ch7 사례 ① | "마법공식 순위(magic_ranking.csv)와 성장주 스크리너 결과(growth_screener.csv)도 같은 페이지에 탭으로 보여줘." | `trading/pages/1_스크리닝.py` |

## 웹 화면 확장 (책의 기능을 대시보드 화면으로)

본문에는 따로 프롬프트가 없다. 이미 만든 코드를 화면으로 옮긴 것이다. 직접 시킨다면 이렇게 말하면 된다.
"○○.py의 기능을 Streamlit 대시보드 pages 폴더에 새 화면으로 만들어줘. 계산은 원래 파일 함수를 그대로 불러 쓰고, 주문이 나가는 버튼은 확인 체크를 해야 눌리게 해줘."
저장소의 리밸런싱·배당(SCHD 재투자) 화면은 계획표와 수량 계산까지만 한다. 주문하지 않는다.

| 화면 | 원래 코드 |
|---|---|
| `trading/pages/0_퀀트.py` | `ch07_strategies/magic_screen_sp500.py` |
| `trading/pages/2_델타관찰.py` | 엑셀 관찰 시트 v5 → `trading/observe_calc.py` |
| `trading/pages/3_전략성과.py` | `trading/strategy_report.py` → `trading/report_calc.py` |
| `trading/pages/4_지표차트.py` | Ch4 이평선·엔벨롭·볼린저 |
| `trading/pages/5_백테스트.py` | `ch05_python_basics/backtest_ma5.py`, `ch07_strategies/ma_support_backtest.py` |
| `trading/pages/6_매수타점.py` | `ch07_strategies/buy_targets.py` |
| `trading/pages/7_리밸런싱.py` | `ch07_strategies/permanent_rebalance.py`, `magic_rebalance.py` |
| `trading/pages/8_배당.py` | `ch07_strategies/schd_reinvest.py`, `dividend_kr.py` |
| `trading/pages/9_운영.py` | `trading/trading.log` 읽기, `config.py`, `notify.py` |
| `trading/pages/시세.py` | `trading/get_price.py`, `trading/strategy_pullback.py` (프롬프트는 파일 맨 위) |
| `trading/pages/관심종목.py` | `trading/watchlist.csv`, `trading/trade_log.csv` (프롬프트는 파일 맨 위) |
| `trading/pages/전략설정.py` | `trading/watchlist.csv`, `trading/config.py` (프롬프트는 파일 맨 위) |

## 주문 페이지 (Ch6 절 05 — 웹 화면에 올리기)

| 위치 | 프롬프트 | 파일 |
|---|---|---|
| Ch6 절 05 · 부록 D 104 | "pages 폴더에 주문 페이지를 만들어줘. 종목코드, 수량, 가격 입력칸과 지정가/시장가 선택을 두고, [매수]·[매도] 버튼을 누르면 order.py의 buy_order, sell_order를 부르게 해줘. … 체크해야 주문이 나가게 해줘. … 맨 위에는 지금 모의투자인지 실전인지 크게 표시해줘." | 저장소에 없음(직접 만든다) |
