# [그림 7-17] 파일질라 접속 후 화면 — 왼쪽은 내 PC, 오른쪽은 서버
# 실행: python _figures/fig_7_17_filezilla_transfer.py
# 로컬 trading ↔ /home/본인계정/trading. 강조: 왼쪽·오른쪽 창, 끌어다 놓는 화살표.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_7_17_filezilla_transfer.html"
OUT_PLAIN = OUT_DIR / "fig_7_17_filezilla_transfer_plain.html"

GREEN = "#03C75A"
TEXT = "#1E1E23"
GRAY = "#6B7280"
LINE = "#C0C0C0"

LOCAL_FILES = [
    ("📁", "trading"),
    ("📄", "main.py"),
    ("📄", "dashboard.py"),
    ("📄", "watchlist.csv"),
    ("📄", ".env"),
    ("📁", "pages"),
]
REMOTE_FILES = [
    ("📁", "trading"),
    ("📄", "main.py"),
    ("📄", "watchlist.csv"),
    ("📄", "trading.log"),
    ("📁", ".venv"),
]

CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 22px 16px 28px; background: #EEF1F4;
  font-family: "Segoe UI", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 14px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.win {{
  max-width: 1040px; margin: 0 auto;
  background: #F0F0F0; border: 1px solid #8A8A8A; border-radius: 4px;
  box-shadow: 0 10px 28px rgba(15,23,42,.14); overflow: hidden;
}}
.titlebar {{
  display: flex; align-items: center; gap: 8px;
  background: linear-gradient(#E8E8E8, #D0D0D0); border-bottom: 1px solid #A0A0A0;
  padding: 6px 10px; font-size: 12.5px; font-weight: 600;
}}
.toolbar {{
  display: flex; gap: 4px; padding: 6px 8px; background: #E8E8E8; border-bottom: 1px solid {LINE};
  font-size: 11.5px;
}}
.toolbar span {{
  padding: 3px 8px; border: 1px solid transparent; border-radius: 2px; color: #333;
}}
.quick {{
  display: flex; gap: 8px; align-items: center; padding: 6px 10px;
  background: #F8F8F8; border-bottom: 1px solid {LINE}; font-size: 12px;
}}
.quick .box {{
  border: 1px solid #8A8A8A; background: #fff; padding: 3px 8px; border-radius: 2px;
  font-family: Consolas, monospace; font-size: 12px;
}}
.panes {{
  display: grid; grid-template-columns: 1fr 48px 1fr; gap: 0; min-height: 340px;
  background: #fff;
}}
.pane {{
  border: 1px solid {LINE}; margin: 8px; border-radius: 3px; overflow: hidden;
  display: flex; flex-direction: column;
}}
.pane.hl {{
  outline: 2px solid {GREEN}; box-shadow: 0 0 0 3px rgba(3,199,90,.25);
}}
.pane-head {{
  background: #E0ECFF; border-bottom: 1px solid #A8C0E0; padding: 5px 8px;
  font-size: 12px; font-weight: 700;
}}
.pane-path {{
  background: #F4F4F4; border-bottom: 1px solid {LINE}; padding: 4px 8px;
  font-family: Consolas, monospace; font-size: 11.5px; color: #333;
}}
.pane-list {{
  flex: 1; padding: 4px 0; font-size: 12.5px; line-height: 1.65;
}}
.pane-list .row {{
  display: flex; gap: 8px; padding: 1px 10px;
}}
.pane-list .row:hover {{ background: #E8F0FF; }}
.pane-list .row.dir {{ font-weight: 700; }}
.mid {{
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; padding: 8px 0;
}}
.arrow {{
  width: 36px; height: 36px; border-radius: 50%;
  background: {GREEN}; color: #fff; font-size: 18px; font-weight: 800;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 2px 8px rgba(3,199,90,.4);
}}
.arrow.hl {{ outline: 2px solid #00A84E; box-shadow: 0 0 0 4px rgba(3,199,90,.35); }}
.arrow.dim {{ background: #B0B0B0; box-shadow: none; outline: none; }}
.mid .cap {{ font-size: 10.5px; color: {GRAY}; text-align: center; font-weight: 700; writing-mode: horizontal-tb; }}
.status {{
  background: #E8E8E8; border-top: 1px solid {LINE}; padding: 5px 10px;
  font-size: 11.5px; color: #333; display: flex; justify-content: space-between;
}}
.note {{ text-align: center; margin-top: 12px; font-size: 12.5px; color: {GRAY}; }}
"""


def file_rows(files: list[tuple[str, str]]) -> str:
    out = []
    for icon, name in files:
        cls = "row dir" if icon == "📁" else "row"
        out.append(f'<div class="{cls}"><span>{icon}</span><span>{name}</span></div>')
    return "".join(out)


def panel(*, highlight: bool = True) -> str:
    pane_l = "pane hl" if highlight else "pane"
    pane_r = "pane hl" if highlight else "pane"
    arr = "arrow hl" if highlight else "arrow dim"
    return f"""
  <div class="win" id="panel-transfer">
    <div class="titlebar">FileZilla — sftp://본인계정@34.64.xxx.xxx</div>
    <div class="toolbar">
      <span>파일</span><span>편집</span><span>보기</span><span>전송</span><span>서버</span><span>도움말</span>
    </div>
    <div class="quick">
      <span>호스트:</span><div class="box">34.64.xxx.xxx</div>
      <span>사용자명:</span><div class="box">본인계정</div>
      <span>포트:</span><div class="box">22</div>
      <span style="margin-left:auto;color:#0A7A32;font-weight:700;">● 연결됨</span>
    </div>
    <div class="panes">
      <div class="{pane_l}">
        <div class="pane-head">로컬 사이트 — 내 PC</div>
        <div class="pane-path">C:\\Users\\user\\python\\systemtrading-cheoeum-gongbu\\trading</div>
        <div class="pane-list">{file_rows(LOCAL_FILES)}</div>
      </div>
      <div class="mid">
        <div class="{arr}">→</div>
        <div class="cap">끌어다<br/>놓기</div>
        <div class="arrow dim" style="background:#90A4C0">←</div>
      </div>
      <div class="{pane_r}">
        <div class="pane-head">원격 사이트 — 서버</div>
        <div class="pane-path">/home/본인계정/trading</div>
        <div class="pane-list">{file_rows(REMOTE_FILES)}</div>
      </div>
    </div>
    <div class="status">
      <span>디렉터리 목록 성공 · SFTP 연결됨</span>
      <span>전송 대기 0 · 실패 0</span>
    </div>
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
  <p class="page-title"><strong>[그림 7-17] 파일질라 접속 후 화면 — 왼쪽은 내 PC, 오른쪽은 서버</strong><br/>
    trading 폴더 나란히 · 끌어다 놓기</p>
  {panel(highlight=highlight)}
  <p class="note">왼쪽(내 PC) → 오른쪽(서버)으로 파일을 끌어다 놓으면 업로드된다.</p>
"""
    return wrap("그림 7-17 파일질라 전송", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_7_17_panel_transfer.html").write_text(
        wrap("파일질라 전송", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_7_17_panel_transfer_plain.html").write_text(
        wrap("파일질라 전송(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
