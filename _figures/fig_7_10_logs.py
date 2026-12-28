# [그림 7-10] 로그 페이지
# 실행: python _figures/fig_7_10_logs.py
# 운영 화면 로그 탭: 서비스 상태(active), 디스크 사용량, 로그·ERROR 빨간 줄, 에러만 보기.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_7_10_logs.html"
OUT_PLAIN = OUT_DIR / "fig_7_10_logs_plain.html"
GREEN = "#03C75A"
UP = "#E5282E"
TEXT = "#1E1E23"
GRAY = "#8B8F96"
LINE = "#E5E8EB"

LOG_LINES = [
    ("info", "2026-11-16 08:00:02,118 [INFO] 토큰 발급 완료 (모의투자)"),
    ("info", "2026-11-16 08:00:02,401 [INFO] [눌림] 시작 — 종목 3개, 기준선 3개 준비"),
    ("info", "2026-11-16 09:12:44,307 [INFO] [매수 접수] 035420 2주 218,500원 주문번호 00001234"),
    ("err",  "2026-11-16 10:03:11,882 [ERROR] [통신 오류] t1101: ReadTimeout"),
    ("info", "2026-11-16 10:03:16,105 [INFO] [매도 접수] 005930 4주 201,000원 주문번호 00001567"),
    ("err",  "2026-11-16 11:22:48,019 [ERROR] Traceback (most recent call last):"),
    ("err",  "2026-11-16 11:22:48,020 [ERROR] ConnectionError: HTTPSConnectionPool(host='openapi.lssec.com')"),
    ("info", "2026-11-16 11:22:53,441 [INFO] 잔고 조회 재시도 — 정상"),
]


CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 24px 20px 32px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 16px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.win {{
  max-width: 980px; margin: 0 auto; background: #fff; border-radius: 12px;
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
.app {{ display: flex; min-height: 520px; }}
.side {{
  width: 168px; flex-shrink: 0; padding: 14px 10px; border-right: 1px solid #EEF0F2;
  font-size: 13px; background: #fff;
}}
.side .nav {{ padding: 7px 10px; border-radius: 8px; margin: 2px 0; color: #4E5968; }}
.side .nav.active {{ background: #E8F8EF; color: {GREEN}; font-weight: 700; }}
.main {{ flex: 1; padding: 18px 20px 22px; }}
h1 {{ margin: 0 0 4px; font-size: 1.55rem; font-weight: 800; letter-spacing: -0.03em; }}
.cap {{ color: {GRAY}; font-size: 13px; margin-bottom: 14px; }}
.tabs {{ display: flex; gap: 4px; border-bottom: 1px solid #EEF0F2; margin-bottom: 16px; }}
.tab {{ padding: 8px 14px; font-size: 14px; font-weight: 600; color: #6B7280; }}
.tab.on {{ color: {TEXT}; font-weight: 800; border-bottom: 2px solid {GREEN}; }}
.metrics {{ display: grid; grid-template-columns: 1fr 1fr 120px; gap: 10px; margin-bottom: 14px; }}
.metric {{
  border: 1px solid {LINE}; border-radius: 12px; padding: 12px 14px; background: #fff;
}}
.metric.hl {{ box-shadow: 0 0 0 2px rgba(3,199,90,.28); }}
.metric .l {{ font-size: 12px; color: #6B7280; font-weight: 600; }}
.metric .v {{ font-size: 22px; font-weight: 800; margin-top: 4px; letter-spacing: -0.03em; }}
.metric .v.active {{ color: {GREEN}; }}
.btn {{
  height: 100%; min-height: 64px; border: 1px solid #DADDE1; border-radius: 10px;
  background: #fff; font-weight: 700; font-size: 14px; color: #333D4B;
  display: flex; align-items: center; justify-content: center;
}}
.check {{
  display: flex; align-items: center; gap: 8px; margin: 0 0 12px; font-size: 14px; font-weight: 600;
}}
.check .box {{
  width: 16px; height: 16px; border: 1.5px solid #B0B5BB; border-radius: 3px; background: #fff;
}}
.log {{
  font-family: Consolas, "Cascadia Mono", monospace; font-size: 12.5px; line-height: 1.55;
  background: #F7F8FA; border: 1px solid {LINE}; border-radius: 10px; padding: 12px 14px;
  max-height: 280px; overflow: hidden;
}}
.log .err {{ color: {UP}; font-weight: 700; }}
.log .err.hl {{
  background: rgba(229,40,46,.10); outline: 2px solid {UP}; border-radius: 3px;
  padding: 1px 4px; display: inline-block; margin: 1px 0;
}}
.log div {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
"""


def log_html(*, highlight: bool = True) -> str:
    rows = []
    for kind, text in LOG_LINES:
        if kind == "err":
            cls = "err hl" if highlight else "err"
            rows.append(f'<div><span class="{cls}">{text}</span></div>')
        else:
            rows.append(f"<div>{text}</div>")
    return "".join(rows)


def panel(*, highlight: bool = True) -> str:
    status_cls = "metric hl" if highlight else "metric"
    return f"""
  <div class="win" id="panel-logs">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">localhost:8501 · 운영</div>
    </div>
    <div class="app">
      <aside class="side">
        <div class="nav">홈</div>
        <div class="nav">스크리닝</div>
        <div class="nav active">운영</div>
        <div class="nav">전략설정</div>
      </aside>
      <div class="main">
        <h1>운영</h1>
        <div class="cap">평소엔 쓸 일이 없다. 그러나 있어야 한다. 소화기처럼.</div>
        <div class="tabs">
          <div class="tab">미체결</div>
          <div class="tab on">로그</div>
          <div class="tab">안전장치·알림</div>
          <div class="tab">비상 청산</div>
        </div>
        <div class="metrics">
          <div class="{status_cls}">
            <div class="l">trading 서비스</div>
            <div class="v active">active</div>
          </div>
          <div class="metric">
            <div class="l">디스크 사용량</div>
            <div class="v">37%</div>
          </div>
          <div class="btn">새로고침</div>
        </div>
        <div class="check"><span class="box"></span> 에러만 보기</div>
        <div class="log">{log_html(highlight=highlight)}</div>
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
  <p class="page-title"><strong>[그림 7-10] 로그 페이지</strong><br/>
    서비스 상태 · 디스크 · ERROR 빨간 줄 · 에러만 보기</p>
  {panel(highlight=highlight)}
"""
    return wrap("그림 7-10 로그 페이지", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_7_10_panel_logs.html").write_text(
        wrap("로그 페이지", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_7_10_panel_logs_plain.html").write_text(
        wrap("로그 페이지(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
