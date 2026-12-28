# [그림 9-5] 시스템 상태 페이지
# 실행: python _figures/fig_9_5_status.py
# 토큰·시세·주문·에러·디스크·텔레그램 6카드. 강조: 시세 멈춤 빨간 카드.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_9_5_status.html"
OUT_PLAIN = OUT_DIR / "fig_9_5_status_plain.html"

GREEN = "#03C75A"
RED = "#E5282E"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

# 시세만 멈춘 상태(빨간 카드) 예시
CARDS = [
    ("오늘 토큰 발급", "08:00:02", False),
    ("마지막 시세 수신", "13:50:01 (12분 전)", True),   # 5분 이상 → 빨강
    ("오늘 주문 건수", "2", False),
    ("오늘 에러 건수", "3", False),
    ("서버 디스크", "42%", False),
    ("마지막 텔레그램", "11:22:53", False),
]

CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 20px 16px 28px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 14px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.win {{
  max-width: 1040px; margin: 0 auto; background: #fff; border-radius: 12px;
  border: 1px solid #D5DAE0; box-shadow: 0 8px 28px rgba(15,23,42,.10); overflow: hidden;
}}
.chrome {{
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #F3F4F6; border-bottom: 1px solid #E5E7EB;
}}
.dot {{ width: 10px; height: 10px; border-radius: 50%; }}
.dot.r {{ background: #FF5F57; }} .dot.y {{ background: #FEBC2E; }} .dot.g {{ background: #28C840; }}
.url {{
  flex: 1; margin-left: 6px; background: #fff; border: 1px solid #E5E7EB;
  border-radius: 6px; padding: 4px 10px; font-size: 11.5px; color: #6B7280;
}}
.app {{ display: flex; }}
.side {{
  width: 140px; flex-shrink: 0; padding: 10px 8px; border-right: 1px solid #EEF0F2; font-size: 12.5px;
}}
.side .nav {{ padding: 6px 8px; border-radius: 8px; margin: 1px 0; color: #4E5968; }}
.side .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
.main {{ flex: 1; padding: 14px 16px 16px; }}
h1 {{ margin: 0 0 2px; font-size: 1.4rem; font-weight: 800; letter-spacing: -0.03em; }}
.cap {{ color: {GRAY}; font-size: 12.5px; margin-bottom: 12px; }}
.cards {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 10px;
}}
.card {{
  border: 1.5px solid {LINE}; border-radius: 12px; padding: 14px 14px 12px; background: #F7F8FA;
}}
.card .l {{ font-size: 12px; color: #6B7280; font-weight: 600; }}
.card .v {{
  font-size: 22px; font-weight: 800; margin-top: 6px; letter-spacing: -0.03em;
  font-variant-numeric: tabular-nums;
}}
.card.red {{
  background: #FDECEC; border-color: {RED};
}}
.card.red .l {{ color: #B42318; }}
.card.red .v {{ color: {RED}; }}
.card.red.hl {{
  box-shadow: 0 0 0 3px rgba(229,40,46,.35);
}}
.note {{ font-size: 12px; color: {GRAY}; margin-bottom: 14px; }}
.tabs {{ display: flex; gap: 2px; border-bottom: 1px solid {LINE}; margin-bottom: 12px; }}
.tab {{ padding: 7px 12px; font-size: 12.5px; color: #6B7280; }}
.tab.on {{ color: {TEXT}; font-weight: 800; border-bottom: 2px solid {GREEN}; }}
.hint {{
  border: 1px dashed #D5DAE0; border-radius: 10px; padding: 14px 16px; background: #FAFBFC;
  font-size: 13px; color: #4E5968; line-height: 1.55;
}}
.hint b {{ color: {TEXT}; }}
.badge {{
  display: inline-block; background: #FDECEC; color: {RED}; font-weight: 700;
  font-size: 12px; padding: 2px 8px; border-radius: 6px; margin-left: 6px;
}}
"""


def cards_html(*, highlight: bool) -> str:
    out = []
    for title, val, danger in CARDS:
        cls = "card red"
        if danger and highlight:
            cls += " hl"
        elif not danger:
            cls = "card"
        out.append(f'<div class="{cls}"><div class="l">{title}</div><div class="v">{val}</div></div>')
    return "".join(out)


def panel(*, highlight: bool = True) -> str:
    return f"""
  <div class="win" id="panel-status">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 운영 · 시스템 상태</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav">홈</div>
        <div class="nav">스크리닝</div>
        <div class="nav active">운영</div>
        <div class="nav">리밸런싱</div>
      </aside>
      <div class="main">
        <h1>운영</h1>
        <div class="cap">체크리스트 대부분을 한 화면에서 본다. 아침에 이 화면만 열면 된다.</div>
        <div class="cards">{cards_html(highlight=highlight)}</div>
        <div class="note">값이 '-'이면 로그에 그 기록이 아직 없다. 시세가 5분 이상 안 오면 빨간 카드.
          <span class="badge">시세 멈춤 예시</span></div>
        <div class="tabs">
          <div class="tab">미체결</div>
          <div class="tab on">로그</div>
          <div class="tab">안전장치·알림</div>
          <div class="tab">비상 청산</div>
        </div>
        <div class="hint">
          <b>로그에서 읽는다.</b> 토큰 발급 · 시세 수신 · [매수/매도 접수] · ERROR · 텔레그램 전송.<br/>
          디스크는 서버 실측. 시세 카드만 5분 초과 시 빨강.
        </div>
      </div>
    </div>
  </div>"""


def wrap(title: str, body: str, *, solo: bool = False) -> str:
    cls = ' class="solo"' if solo else ""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"/>
<style>{CSS}</style>
</head>
<body{cls}>
{body}
</body>
</html>
"""


def build(*, highlight: bool = True) -> str:
    body = f"""
  <p class="page-title"><strong>[그림 9-5] 시스템 상태 페이지</strong><br/>
    토큰 · 시세 · 주문 · 에러 · 디스크 · 텔레그램 — 시세 멈춤은 빨간 카드</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 9-5 시스템 상태", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_9_5_panel_status.html").write_text(
        wrap("시스템 상태", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_9_5_panel_status_plain.html").write_text(
        wrap("시스템 상태(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
