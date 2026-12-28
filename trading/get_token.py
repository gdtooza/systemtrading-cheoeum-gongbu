# Chapter 6 절 03 — 토큰 발급
# 프롬프트: ".env에 넣어 둔 LS증권 앱키와 시크릿키로 토큰을 받아 오는 코드 짜줘.
#           다른 파일에서도 불러 쓸 수 있게 함수로 만들고, 파일 이름은 get_token.py로.
#           @ls-openapi-tr-guides.json 참고"
#
# 명세(ls-openapi-tr-guides.json)의 '접근토큰 발급' 항목을 따랐다.
#   주소   : POST https://openapi.ls-sec.co.kr:8080/oauth2/token
#   형식   : application/x-www-form-urlencoded
#   보낼 값: grant_type="client_credentials", appkey, appsecretkey, scope="oob"
#   받는 값: access_token(접근토큰), expire_in(유효기간, 초), token_type("Bearer")
#
# 토큰은 한 번 받으면 하루 가까이 쓸 수 있다. 부를 때마다 새로 받지 않도록
# token.json에 저장해 두고, 만료되기 전까지는 저장된 토큰을 돌려준다.
import hashlib
import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")          # trading 폴더의 .env
load_dotenv(HERE.parent / ".env")   # 저장소 맨 위의 .env (먼저 읽은 값이 우선)

# ── 다른 파일에서도 가져다 쓰는 설정값 ──
BASE_URL = "https://openapi.ls-sec.co.kr:8080"                 # REST 주소 (모의·실전 같음)
WS_URL_REAL = "wss://openapi.ls-sec.co.kr:9443/websocket/stock"  # 실시간 시세, 실전
WS_URL_MOCK = "wss://openapi.ls-sec.co.kr:29443/websocket/stock" # 실시간 시세, 모의투자
# 이 저장소의 코드는 조회만 하고 주문은 내지 않는다(ls_api.py의 조회TR).
# LS증권은 모의투자와 실전의 REST 주소가 같고, 어느 계좌를 볼지는 앱키가 정한다. .env에는 모의투자용 앱키를 넣는다.
IS_MOCK = True          # 실시간 시세(realtime_price.py)가 모의투자 주소로 접속한다

TOKEN_FILE = HERE / "token.json"   # 받은 토큰을 저장해 두는 파일 (.gitignore에 들어 있다)
여유초 = 600                        # 만료 10분 전부터는 새로 받는다


def 앱키_지문() -> str:
    """앱키가 바뀌었는지 알아보는 짧은 표시. 이 값으로 앱키를 되돌려 알아낼 수는 없다."""
    app_key = os.getenv("LS_APP_KEY") or ""
    return hashlib.sha256(app_key.encode()).hexdigest()[:16] if app_key else ""


def _저장된_토큰():
    """token.json에 쓸 만한 토큰이 있으면 돌려주고, 없으면 None."""
    if not TOKEN_FILE.exists():
        return None
    saved = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
    아직_유효 = saved.get("expires_at", 0) > time.time() + 여유초
    같은_키 = bool(앱키_지문()) and saved.get("key") == 앱키_지문()   # .env의 앱키를 바꿨으면 다시 받는다
    return saved.get("access_token") if 아직_유효 and 같은_키 else None


def get_token(force: bool = False) -> str:
    """LS증권 접근토큰 문자열을 돌려준다.

    force=True면 저장된 토큰을 무시하고 새로 받는다.
    """
    if not force:
        token = _저장된_토큰()
        if token:
            return token

    app_key = os.getenv("LS_APP_KEY")
    app_secret = os.getenv("LS_APP_SECRET")
    if not app_key or not app_secret:
        raise RuntimeError(".env에 LS_APP_KEY, LS_APP_SECRET을 넣어 주세요. (.env.example 참고)")

    res = requests.post(
        f"{BASE_URL}/oauth2/token",
        headers={"content-type": "application/x-www-form-urlencoded"},
        data={
            "grant_type": "client_credentials",
            "appkey": app_key,
            "appsecretkey": app_secret,
            "scope": "oob",
        },
        timeout=10,
    )
    if res.status_code != 200:
        raise RuntimeError(f"토큰 발급 실패 ({res.status_code}): {res.text}")

    data = res.json()
    token = data["access_token"]
    # 명세에는 expire_in으로 적혀 있지만, 혹시 몰라 expires_in도 받아 준다.
    유효초 = int(data.get("expire_in") or data.get("expires_in") or 86400)

    TOKEN_FILE.write_text(
        json.dumps({"access_token": token,
                    "expires_at": time.time() + 유효초,
                    "key": 앱키_지문()}),
        encoding="utf-8",
    )
    return token


if __name__ == "__main__":
    t = get_token(force=True)
    print("토큰 발급 성공:", t[:20] + "...")
