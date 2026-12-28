# Chapter 7 사례 ① — 거래대금 상위 스크리닝 (명령줄 실행용)
# 프롬프트:
#  "오늘 코스피·코스닥 전체 종목에서 거래대금 상위 100개 뽑고, 등락률 높은 순으로 정렬하고, 관리종목 제외하는 스크리닝 코드 짜줘. LS증권 API 써줘."
#  "아래는 LS증권 t1463(거래대금 상위) API 문서야. … screen_result.csv에 저장해줘. 종목코드는 문자열(dtype=str)로 다뤄줘."
# 본체는 trading/screener.py에 있다(대시보드 스크리닝 화면과 같이 쓰려고 서버에 올라가는 trading 폴더에 둠).
# 실행: python screen_volume_leaders.py [전체|코스피|코스닥] [뽑을 종목 수]
import sys

import _path  # noqa: F401
from screener import run

결과 = run(sys.argv[1] if len(sys.argv) > 1 else "전체", int(sys.argv[2]) if len(sys.argv) > 2 else 100)
print(결과.head(30).to_string(index=False))
print(f"\n{len(결과)}종목 → trading/screen_result.csv. 웹에서 보려면: streamlit run dashboard.py → 왼쪽 메뉴 '스크리닝'")
print("정한 조건으로 계산한 순서다. 추천 목록이 아니다.")
