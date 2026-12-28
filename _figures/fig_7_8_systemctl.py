# [그림 7-8] systemctl status로 확인한 정상 동작 화면
# 실행: python _figures/fig_7_8_systemctl.py
# GCP 브라우저 SSH에서 sudo systemctl status trading 결과.
# 강조본(초록 active running) + 원본(박스 없음) HTML을 만든다.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_7_8_systemctl.html"
OUT_PLAIN = OUT_DIR / "fig_7_8_systemctl_plain.html"

CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; padding: 24px 20px 32px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: #1E1E23;
}
body.solo { padding: 16px; background: transparent; }
.page-title {
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 16px; font-weight: 600;
}
.page-title strong { color: #1E1E23; font-size: 18px; }
.term {
  max-width: 860px; margin: 0 auto;
  background: #0C0C0C; color: #F3F3F3; border-radius: 10px; overflow: hidden;
  box-shadow: 0 10px 28px rgba(15,23,42,.16); border: 1px solid #2A2A2A;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 13.5px; line-height: 1.45;
}
.term-bar {
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #1E1E1E; border-bottom: 1px solid #2E2E2E;
}
.dot { width: 10px; height: 10px; border-radius: 50%; }
.dot.r { background: #FF5F57; } .dot.y { background: #FEBC2E; } .dot.g { background: #28C840; }
.term-title {
  margin-left: 6px; font-size: 12px; color: #B0B0B0;
  font-family: "Pretendard", sans-serif;
}
.gcp {
  margin-left: auto; font-size: 11px; color: #8AB4F8;
  font-family: "Pretendard", sans-serif; font-weight: 600;
}
.term-body { padding: 14px 16px 18px; white-space: pre; overflow-x: auto; }
.prompt { color: #DCDCAA; }
.unit { color: #FFFFFF; font-weight: 700; }
.dim { color: #A8A8A8; }
.active {
  color: #3DDC84; font-weight: 800;
}
.active.hl {
  background: rgba(61,220,132,.16);
  outline: 2px solid #3DDC84;
  border-radius: 3px;
  padding: 0 4px;
}
.pid { color: #9CDCFE; }
.path { color: #CE9178; }
"""


def status_body(*, highlight: bool = True) -> str:
    active = (
        '<span class="active hl">active (running)</span>'
        if highlight
        else '<span class="active">active (running)</span>'
    )
    return f"""<span class="prompt">본인계정@instance-1:~$</span> sudo systemctl status trading
● trading.service - Trading main.py
     Loaded: loaded (/etc/systemd/system/trading.service; <span class="dim">enabled</span>; vendor preset: enabled)
     Active: {active} since Mon 2026-11-16 08:00:02 KST; 5h 35min ago
   Main PID: <span class="pid">1842</span> (python)
      Tasks: 3 (limit: 1141)
     Memory: 48.6M
        CPU: 1min 12.408s
     CGroup: /system.slice/trading.service
             └─1842 <span class="path">/home/본인계정/trading/.venv/bin/python</span> /home/본인계정/trading/main.py

Nov 16 08:00:02 instance-1 systemd[1]: Started Trading main.py."""


def panel(*, highlight: bool = True) -> str:
    return f"""
      <div class="term" id="panel-status">
        <div class="term-bar">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <span class="term-title">Browser SSH — instance-1</span>
          <span class="gcp">GCP</span>
        </div>
        <div class="term-body">{status_body(highlight=highlight)}</div>
      </div>"""


def wrap(title: str, body: str, *, solo: bool = False) -> str:
    cls = ' class="solo"' if solo else ""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<style>{CSS}</style>
</head>
<body{cls}>
{body}
</body>
</html>
"""


def build(*, highlight: bool = True) -> str:
    body = f"""
  <p class="page-title"><strong>[그림 7-8] systemctl status로 확인한 정상 동작 화면</strong><br/>
    GCP 브라우저 SSH · sudo systemctl status trading</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 7-8 systemctl status", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_7_8_panel_status.html").write_text(
        wrap("systemctl status", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_7_8_panel_status_plain.html").write_text(
        wrap("systemctl status (원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    print("패널: fig_7_8_panel_status.html / fig_7_8_panel_status_plain.html")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
