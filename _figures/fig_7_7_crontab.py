# [그림 7-7] crontab -e 편집 화면
# 실행: python _figures/fig_7_7_crontab.py
# 합성본 + 창별 HTML(편집기 선택 / nano)을 만든다.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_7_7_crontab.html"
PANELS = {
    "select": OUT_DIR / "fig_7_7_panel_select.html",
    "nano": OUT_DIR / "fig_7_7_panel_nano.html",
    "select_plain": OUT_DIR / "fig_7_7_panel_select_plain.html",
    "nano_plain": OUT_DIR / "fig_7_7_panel_nano_plain.html",
}

# ch09_server/crontab.txt 와 같은 두 줄 (본문·부록 D 46)
LINE1 = "0 8 * * 1-5  cd /home/본인계정/trading && .venv/bin/python main.py >> trading.log 2>&1"
LINE2 = '0 20 * * 1-5 pkill -f "/home/본인계정/trading/main.py"'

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
.stack {
  display: flex; flex-direction: column; gap: 14px;
  max-width: 920px; margin: 0 auto;
}
.label {
  text-align: center; font-size: 12.5px; font-weight: 700; color: #4E5968; margin: 0 0 6px;
}
.label span {
  display: inline-block; padding: 3px 10px; border-radius: 999px;
  background: #fff; border: 1px solid #DDE1E6;
}
.term {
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
.term-body { padding: 14px 16px 16px; white-space: pre-wrap; }
.prompt { color: #DCDCAA; }
.muted { color: #A0A0A0; }
.hl-line {
  display: inline-block; background: rgba(3,199,90,.22);
  outline: 2px solid #03C75A; border-radius: 3px; padding: 0 4px; margin: 1px 0;
  color: #E8FFE8; font-weight: 700;
}
.nano {
  background: #000; color: #fff; border-radius: 10px; overflow: hidden;
  box-shadow: 0 10px 28px rgba(15,23,42,.16); border: 1px solid #2A2A2A;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 13.5px; line-height: 1.4;
}
.nano-title {
  background: #fff; color: #000; text-align: center; font-weight: 700;
  padding: 3px 8px; font-size: 13px;
}
.nano-body {
  padding: 10px 12px 8px; min-height: 168px; white-space: pre;
}
.cron-line {
  background: rgba(59,130,246,.28);
  outline: 2px solid #60A5FA; border-radius: 2px;
  display: block; padding: 1px 4px; margin: 2px 0; color: #EAF2FF;
}
.nano-status {
  background: #fff; color: #000; padding: 2px 8px; font-size: 12.5px;
}
.nano-help {
  background: #000; color: #fff; padding: 6px 10px 10px; font-size: 12.5px;
  line-height: 1.55;
}
.nano-help .row { white-space: pre; }
.key {
  background: #fff; color: #000; font-weight: 800; padding: 0 3px;
  border-radius: 2px;
}
.key.hot {
  background: #FDE68A; color: #000; box-shadow: 0 0 0 2px #F59E0B;
}
"""


def parts(*, highlight: bool = True) -> dict[str, str]:
    if highlight:
        nano1 = '  <span class="hl-line">1. /bin/nano        &lt;---- easiest</span>'
        choice = '<span class="hl-line">1</span>'
        line1 = f'<span class="cron-line">{LINE1}</span>'
        line2 = f'<span class="cron-line">{LINE2}</span>'
        o_key, x_key = '<span class="key hot">^O</span>', '<span class="key hot">^X</span>'
    else:
        nano1 = "  1. /bin/nano        &lt;---- easiest"
        choice = "1"
        line1, line2 = LINE1, LINE2
        o_key, x_key = '<span class="key">^O</span>', '<span class="key">^X</span>'

    select = f"""
      <div class="term" id="panel-select">
        <div class="term-bar">
          <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
          <span class="term-title">SSH — Ubuntu</span>
        </div>
        <div class="term-body"><span class="prompt">user@server:~$</span> crontab -e

<span class="muted">Select an editor.  To change later, run 'select-editor'.</span>
{nano1}
  2. /usr/bin/vim.basic
  3. /usr/bin/vim.tiny
  4. /bin/ed

Choose 1-4 [1]: {choice}</div>
      </div>"""

    nano = f"""
      <div class="nano" id="panel-nano">
        <div class="nano-title">GNU nano 6.2 &nbsp;&nbsp;/tmp/crontab.XXXXXX/crontab</div>
        <div class="nano-body"># Edit this file to introduce tasks to be run by cron.
#
# m h  dom mon dow   command
{line1}
{line2}
</div>
        <div class="nano-status">[ New File ]&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Modified</div>
        <div class="nano-help">
          <div class="row"><span class="key">^G</span> Get Help  {o_key} Write Out  <span class="key">^W</span> Where Is  <span class="key">^K</span> Cut Text  <span class="key">^J</span> Justify   <span class="key">^C</span> Cur Pos</div>
          <div class="row">{x_key} Exit      <span class="key">^R</span> Read File  <span class="key">^\\</span> Replace   <span class="key">^U</span> Uncut Text<span class="key">^T</span> To Spell  <span class="key">^_</span> Go To Line</div>
        </div>
      </div>"""
    return {"select": select, "nano": nano}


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
    p = parts(highlight=highlight)
    body = f"""
  <p class="page-title"><strong>[그림 7-7] crontab -e 편집 화면</strong><br/>
    편집기 선택 → nano에 두 줄 입력 → ^O 저장 · ^X 종료</p>
  <div class="stack">
    <div>
      <div class="label"><span>① 첫 실행 — 편집기 선택</span></div>
      {p['select']}
    </div>
    <div>
      <div class="label"><span>② nano — 두 줄 입력 · 하단 단축키</span></div>
      {p['nano']}
    </div>
  </div>
"""
    return wrap("그림 7-7 crontab -e 편집 화면", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    hi = parts(highlight=True)
    plain = parts(highlight=False)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    (OUT_DIR / "fig_7_7_crontab_plain.html").write_text(build(highlight=False), encoding="utf-8")
    PANELS["select"].write_text(wrap("편집기 선택", hi["select"], solo=True), encoding="utf-8")
    PANELS["nano"].write_text(wrap("nano 편집", hi["nano"], solo=True), encoding="utf-8")
    PANELS["select_plain"].write_text(wrap("편집기 선택(원본)", plain["select"], solo=True), encoding="utf-8")
    PANELS["nano_plain"].write_text(wrap("nano 편집(원본)", plain["nano"], solo=True), encoding="utf-8")
    print(f"HTML: {OUT_HTML}")
    for path in PANELS.values():
        print(f"패널: {path}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())



if __name__ == "__main__":
    main()
