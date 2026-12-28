# LS증권 REST 호출 공통 함수
# 여러 파일이 같은 요청 코드를 반복하지 않도록 한곳에 모았다. 아래 Chapter 8 절 03 프롬프트가 여기에 들어 있다.
#  - "API 응답이 빈 값이거나 None일 때 에러 없이 건너뛰는 예외 처리 추가해줘."
#  - "API 요청에 타임아웃 5초 설정하고, 타임아웃 시 텔레그램 알림 보내는 코드 추가해줘."
# 그리고 TR별 초당 호출 한도(t1101 10건, t0424 2건 등)를 지키도록 호출 간격을 둔다.
#
# 이 저장소에는 주문 기능이 없다. 아래 '조회TR'에 적힌 것만 증권사로 보내고 나머지는 모두 거절한다.
import logging
import time

import requests

from get_token import BASE_URL, get_token

log = logging.getLogger("trading")

# 보내도 되는 조회 TR과 초당 호출 한도 (ls-openapi-tr-guides.json의 transactionPerSec 값)
조회TR = {"t1101": 10,       # 현재가·호가
        "t8451": 1,        # 일봉
        "t0424": 2,        # 잔고
        "t1463": 1,        # 거래대금 상위
        "t1511": 10,       # 업종(코스피) 지수
        "g3101": 10,       # 해외주식 현재가
        "COSOQ00201": 1}   # 해외주식 잔고
_last_call: dict[str, float] = {}


def _wait(tr_cd: str):
    gap = 1.0 / 조회TR[tr_cd] + 0.05
    elapsed = time.time() - _last_call.get(tr_cd, 0)
    if elapsed < gap:
        time.sleep(gap - elapsed)
    _last_call[tr_cd] = time.time()


def plain_code(code: str) -> str:
    """'A005930' → '005930'"""
    code = str(code).strip()
    return code[1:] if code[:1].upper() == "A" and len(code) == 7 else code


def 이름_정리(이름) -> str:
    """LS증권은 긴 종목명을 20바이트에서 잘라 보낸다. 한글이 반쪽만 남아 깨진 끝 글자와, 짝 없이 남은 여는 괄호를 뗀다.
    예: 'KODEX CD금리액티브(\ufffd' → 'KODEX CD금리액티브'"""
    return str(이름 or "").strip().rstrip("\ufffd").rstrip(" (")


def call(path: str, tr_cd: str, body: dict, tr_cont: str = "N", tr_cont_key: str = "",
         return_headers: bool = False):
    """
    LS증권 REST TR 호출. 실패하면 예외 대신 None을 돌려준다(호출한 쪽에서 건너뛰면 된다).
    단, 앱키가 없거나 토큰을 못 받으면 get_token()이 RuntimeError를 낸다.
    return_headers=True면 (응답JSON, 응답헤더) — 연속조회(tr_cont)를 할 때 쓴다.
    """
    if tr_cd not in 조회TR:
        log.error(f"[거절] {tr_cd}: 조회 목록에 없는 TR이라 보내지 않았다. 이 저장소는 조회만 한다.")
        return (None, {}) if return_headers else None
    _wait(tr_cd)
    headers = {
        "content-type": "application/json; charset=utf-8",
        "authorization": f"Bearer {get_token()}",
        "tr_cd": tr_cd,
        "tr_cont": tr_cont,
        "tr_cont_key": tr_cont_key,
    }
    try:
        res = requests.post(BASE_URL + path, headers=headers, json=body, timeout=5)
    except requests.Timeout:
        msg = f"[타임아웃] {tr_cd} 응답이 5초 넘게 없다."
        log.warning(msg)
        _notify(msg)
        return (None, {}) if return_headers else None
    except requests.RequestException as e:
        log.warning(f"[통신 오류] {tr_cd}: {e}")
        return (None, {}) if return_headers else None

    try:
        data = res.json()
    except ValueError:
        data = None
    if res.status_code != 200 or not data:
        log.warning(f"[응답 오류] {tr_cd} HTTP {res.status_code}: {res.text[:200]}")
        return (None, dict(res.headers)) if return_headers else None

    rsp_cd, rsp_msg = str(data.get("rsp_cd", "")), data.get("rsp_msg", "")
    log.debug(f"{tr_cd} {rsp_cd} {rsp_msg}")
    return (data, dict(res.headers)) if return_headers else data


def _notify(msg: str):
    try:
        from notify import send_message
        send_message(msg)
    except Exception:
        pass
