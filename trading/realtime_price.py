# Chapter 6 절 03 — 웹소켓 실시간 시세
# 프롬프트: "LS증권 웹소켓으로 삼성전자 실시간 시세 받아오는 코드 짜줘. TR은 US3이고, 종목코드는 U005930 뒤에 공백 3자리 붙여야 해.
#           체결될 때마다 현재가 출력해줘. API 명세는 첨부한 ls-openapi-tr-guides.json의 US3 항목 참고."
# Chapter 8 절 03: "웹소켓 연결이 끊겼을 때 자동으로 재연결하는 코드 추가해줘."
import asyncio
import json
import sys

import websockets

from get_token import IS_MOCK, WS_URL_MOCK, WS_URL_REAL, get_token


def tr_key(종목코드: str) -> str:
    # US3(통합 체결)는 'U' + 단축코드 6자리 + 공백 3자리 = 10자리
    return f"U{종목코드}".ljust(10)


async def run(종목들: list[str]):
    url = WS_URL_MOCK if IS_MOCK else WS_URL_REAL
    대기 = 1
    while True:                                   # 끊기면 다시 붙는다
        try:
            async with websockets.connect(url, ping_interval=30) as ws:
                토큰 = get_token()
                for code in 종목들:
                    await ws.send(json.dumps({"header": {"token": 토큰, "tr_type": "3"},
                                              "body": {"tr_cd": "US3", "tr_key": tr_key(code)}}))
                print(f"연결됨: {url} / {종목들}")
                대기 = 1
                async for raw in ws:
                    msg = json.loads(raw)
                    body = msg.get("body")
                    if not body:                  # 등록 응답 등 시세가 아닌 메시지
                        continue
                    print(f"{body.get('chetime')} {body.get('shcode')} 현재가 {int(body.get('price', 0)):,} "
                          f"체결량 {body.get('cvolume')} ({body.get('cgubun')})")
        except (websockets.ConnectionClosed, OSError) as e:
            print(f"연결 끊김: {e} → {대기}초 뒤 재연결")
            await asyncio.sleep(대기)
            대기 = min(대기 * 2, 60)             # 1, 2, 4 … 최대 60초


if __name__ == "__main__":
    try:
        asyncio.run(run(sys.argv[1:] or ["005930"]))
    except KeyboardInterrupt:
        print("종료")
