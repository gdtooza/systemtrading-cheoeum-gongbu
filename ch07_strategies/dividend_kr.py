# Chapter 7 사례 ③ 변형 2 — 국내 배당 정보 (공공데이터포털)
# 프롬프트: "공공데이터포털 '금융위원회 주식배당정보' API(GetStocDiviInfoService_V2)로 특정 회사의 배당기준일, 현금배당지급일,
#           주당 배당금을 조회하는 코드 짜줘. 활용가이드는 아래야. [가이드 문서 붙여넣기]"
#
# ※ 본문 원칙대로 '활용가이드'를 붙여서 만든 코드다. 엔드포인트와 요청 변수 이름은 공공데이터포털이 바꿀 수 있다.
#   실행 전에 data.go.kr '금융위원회_주식배당정보' 페이지의 활용가이드와 아래 상수가 같은지 꼭 확인한다.
# .env 에 DATA_GO_KR_KEY (일반 인증키, Decoding 값)를 넣는다.
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

저장소 = Path(__file__).resolve().parent.parent
load_dotenv(저장소 / "trading" / ".env")   # trading 폴더의 .env
load_dotenv(저장소 / ".env")               # 저장소 맨 위의 .env (먼저 읽은 값이 우선)
URL = "https://apis.data.go.kr/1160100/GetStocDiviInfoService_V2/getDiviInfo_V2"   # 활용가이드에서 확인


def get_dividends(회사명: str, 건수: int = 20) -> list[dict]:
    # 응답은 오래된 배당부터 온다. 한 번에 받아 최근 건만 남긴다.
    params = {"serviceKey": os.getenv("DATA_GO_KR_KEY"), "resultType": "json",
              "numOfRows": 1000, "pageNo": 1, "stckIssuCmpyNm": 회사명}       # 변수명은 활용가이드 기준으로 확인
    r = requests.get(URL, params=params, timeout=10)
    r.raise_for_status()
    items = r.json().get("response", {}).get("body", {}).get("items", {}).get("item", [])
    items = [items] if isinstance(items, dict) else items
    rows = [{"배당기준일": x.get("dvdnBasDt"), "현금배당지급일": x.get("cashDvdnPayDt"),
             "주당배당금": x.get("stckGenrDvdnAmt"), "구분": x.get("scrsItmsKcdNm"),
             "회사명": x.get("stckIssuCmpyNm")} for x in items]
    rows.sort(key=lambda x: x["배당기준일"] or "", reverse=True)
    return rows[:건수]


if __name__ == "__main__":
    for row in get_dividends(sys.argv[1] if len(sys.argv) > 1 else "삼성전자"):
        print(row)
