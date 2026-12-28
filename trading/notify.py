# Chapter 9 절 04 — 텔레그램 알림
# 프롬프트: "텔레그램 봇으로 메시지 보내는 함수 만들어줘. .env에 넣어둔 TELEGRAM_TOKEN과 TELEGRAM_CHAT_ID를 읽어서 쓰게."
import logging
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")
load_dotenv(HERE.parent / ".env")
log = logging.getLogger("trading")


def send_message(text: str) -> bool:
    token, chat_id = os.getenv("TELEGRAM_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("[텔레그램 미설정]", text)       # 설정 전에는 화면에만 찍는다
        return False
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                          data={"chat_id": chat_id, "text": text}, timeout=5)
        if r.ok:
            log.info("텔레그램 전송")           # 운영 카드: 마지막 텔레그램 시각
        return r.ok
    except requests.RequestException:
        return False


if __name__ == "__main__":
    print("전송 성공" if send_message("자동매매 알림 테스트") else "전송 실패 — .env를 확인하자")
