# Chapter 6 절 05 · Chapter 9 절 04 · Chapter 8 절 07·02 — 운영 화면
#  - 로그(trading.log) 보기 — 무엇을 언제 판단했나
#    프롬프트: "pages/9_운영.py를 만들어줘. trading.log 마지막 200줄을 보여주고 ERROR가 들어간 줄은 빨간색으로.
#              '에러만 보기' 체크박스와 새로고침 버튼도. 상단에 trading 서비스가 돌고 있는지(systemctl is-active)와
#              서버 디스크 사용량을 숫자로 보여줘."
#  - 시스템 상태 카드 (Ch8 절 07)
#    프롬프트: "pages/9_운영.py 상단에 시스템 상태 카드를 붙여줘. 오늘 토큰 발급 시각, 마지막 시세 수신 시각,
#              오늘 주문 건수, 오늘 에러 건수, 서버 디스크 사용량, 마지막 텔레그램 전송 시각을 카드로 보여줘.
#              마지막 시세가 5분 이상 멈췄으면 그 카드는 빨갛게."
#  - 안전장치 설정(config.py) 보기, 텔레그램 테스트
# 저장소에는 주문 기능이 없다. 그래서 주문 건수 대신 조건에 닿은 건수를 센다.
import os
import re
import shutil
import subprocess
import sys as _sys
import pathlib as _pl
from datetime import datetime
from html import escape
from pathlib import Path

_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent.parent))  # trading 폴더

import pandas as pd

from webutil import HERE, setup

st = setup("운영", "체크리스트 대부분을 한 화면에서 본다. 아침에 이 화면만 열면 된다.")
LOG = HERE / "trading.log"
TS = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})")


def 서비스_상태() -> str:
    """systemctl is-active trading. 로컬·미설치면 inactive 등으로 나온다."""
    try:
        r = subprocess.run(["systemctl", "is-active", "trading"], capture_output=True, text=True, timeout=3)
        return (r.stdout or r.stderr or "unknown").strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return "unavailable"


def 디스크_사용률() -> float:
    u = shutil.disk_usage(HERE if os.name == "nt" else "/")
    return u.used / u.total * 100


def _시각(line: str) -> datetime | None:
    m = TS.match(line)
    return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S") if m else None


def 시스템_상태(log_path: Path) -> dict:
    """trading.log에서 운영 카드 값을 뽑는다. 없으면 '-'."""
    오늘 = datetime.now().strftime("%Y-%m-%d")
    out = {"토큰": "-", "시세": None, "조건": 0, "에러": 0, "텔레그램": "-"}
    if not log_path.exists():
        return out
    for line in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        ts = _시각(line)
        if ts is None or ts.strftime("%Y-%m-%d") != 오늘:
            # 시세·텔레그램은 '마지막'이라 날짜 무관하게 갱신
            if "시세 수신" in line and ts:
                out["시세"] = ts
            if "텔레그램 전송" in line and ts:
                out["텔레그램"] = ts.strftime("%H:%M:%S")
            continue
        if "토큰 발급" in line:
            out["토큰"] = ts.strftime("%H:%M:%S")
        if "시세 수신" in line:
            out["시세"] = ts
        if "[조건 닿음]" in line:
            out["조건"] += 1
        if "[ERROR]" in line or " ERROR " in line:
            out["에러"] += 1
        if "텔레그램 전송" in line:
            out["텔레그램"] = ts.strftime("%H:%M:%S")
    return out


# ── 상단 시스템 상태 카드
상태 = 시스템_상태(LOG)
디스크 = 디스크_사용률()
시세_ts = 상태["시세"]
시세_멈춤 = False
if 시세_ts is None:
    시세표기 = "-"
else:
    경과 = (datetime.now() - 시세_ts).total_seconds()
    시세_멈춤 = 경과 > 5 * 60
    시세표기 = 시세_ts.strftime("%H:%M:%S")
    if 시세_멈춤:
        시세표기 += f" ({int(경과 // 60)}분 전)"

카드 = [
    ("오늘 토큰 발급", 상태["토큰"], False),
    ("마지막 시세 수신", 시세표기, 시세_멈춤),
    ("오늘 조건 닿음", str(상태["조건"]), False),
    ("오늘 에러 건수", str(상태["에러"]), 상태["에러"] > 0),
    ("서버 디스크", f"{디스크:.0f}%", 디스크 >= 90),
    ("마지막 텔레그램", 상태["텔레그램"], False),
]
cols = st.columns(6)
for col, (제목, 값, 경고) in zip(cols, 카드):
    bg = "#FDECEC" if 경고 else "#F7F8FA"
    border = "#E5282E" if 경고 else "#E5E8EB"
    color = "#E5282E" if 경고 else "#1E1E23"
    col.html(
        f'<div style="background:{bg};border:1.5px solid {border};border-radius:12px;padding:12px 14px;">'
        f'<div style="font-size:12px;color:#6B7280;font-weight:600;">{제목}</div>'
        f'<div style="font-size:20px;font-weight:800;color:{color};margin-top:4px;letter-spacing:-0.02em;">{값}</div>'
        f"</div>"
    )
st.caption("값이 '-'이면 로그에 그 기록이 아직 없다. 시세가 5분 이상 안 오면 빨간 카드.")
if st.button("상태 새로고침", key="status_refresh"):
    st.rerun()

t1, t2 = st.tabs(["로그", "안전장치·알림"])

with t1:
    svc = 서비스_상태()
    m1, m2, m3 = st.columns([2, 2, 1])
    m1.metric("trading 서비스", svc)
    m2.metric("디스크 사용량", f"{디스크:.0f}%")
    if m3.button("새로고침", use_container_width=True):
        st.rerun()

    에러만 = st.checkbox("에러만 보기")
    if LOG.exists():
        lines = LOG.read_text(encoding="utf-8", errors="ignore").splitlines()[-200:]
        if 에러만:
            lines = [l for l in lines if "ERROR" in l]
        if not lines:
            st.info("해당 줄이 없다." if 에러만 else "trading.log가 비어 있다.")
        else:
            줄 = []
            for l in lines:
                글 = escape(l)
                if "ERROR" in l:
                    줄.append(f'<div style="color:#E5282E;font-weight:600">{글}</div>')
                else:
                    줄.append(f"<div>{글}</div>")
            st.html(
                '<div style="font-family:Consolas,monospace;font-size:12.5px;line-height:1.5;'
                'background:#F7F8FA;border:1px solid #E5E8EB;border-radius:10px;padding:12px 14px;'
                'max-height:480px;overflow:auto">' + "".join(줄) + "</div>"
            )
        st.caption("처음 며칠은 로그를 꼭 들여다본다. 조용히 잘못 도는 걸 초반에 잡는 가장 확실한 방법이다(Chapter 6 절 08).")
    else:
        st.info("trading.log가 아직 없다. 계좌 화면에서 조건 지켜보기를 켜면 생긴다.")
        st.page_link("pages/계좌.py", label="계좌로 이동")


with t2:
    import config
    설정 = {k: getattr(config, k) for k in dir(config) if k.isupper()}
    st.dataframe(pd.DataFrame([{"항목": k, "값": "꺼짐(None)" if v is None else str(v)} for k, v in 설정.items()]),
                 hide_index=True, use_container_width=True)
    st.caption("바꾸려면 trading/config.py를 고친다. None이면 그 장치는 꺼져 있다(Chapter 6 절 06, Chapter 8 절 02). 동시 보유 종목 수와 일일 손실 한도는 전략 설정 화면에서도 고칠 수 있다.")
    st.page_link("pages/전략설정.py", label="전략 설정으로 이동")
    if st.button("텔레그램 테스트 메시지 보내기"):
        from notify import send_message
        st.write("전송 성공" if send_message("대시보드에서 보낸 테스트 메시지") else "전송 실패 — .env의 TELEGRAM_TOKEN·CHAT_ID 확인")
