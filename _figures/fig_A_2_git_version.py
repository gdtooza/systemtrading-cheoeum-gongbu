# [그림 A-2] 깃 설치 확인
# 실행: python _figures/fig_A_2_git_version.py
# Cursor 터미널에 git --version 입력 → git version 2.xx 출력. 강조: 버전 숫자.
from __future__ import annotations

import subprocess
import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_A_2_git_version.html"
OUT_PLAIN = OUT_DIR / "fig_A_2_git_version_plain.html"


def real_version() -> str:
    try:
        r = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=5)
        line = (r.stdout or r.stderr or "").strip().splitlines()[0] if (r.stdout or r.stderr) else ""
        if line.startswith("git version"):
            return line
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass
    return "git version 2.50.1.windows.1"


VERSION_LINE = real_version()
# 강조용: "git version " 뒤 숫자만
VER_NUM = VERSION_LINE.replace("git version ", "", 1) if VERSION_LINE.startswith("git version ") else VERSION_LINE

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
.win {
  max-width: 780px; margin: 0 auto; background: #1E1E1E; border-radius: 12px;
  border: 1px solid #2A2A2A; box-shadow: 0 10px 28px rgba(15,23,42,.18); overflow: hidden;
}
.chrome {
  display: flex; align-items: center; gap: 8px;
  padding: 9px 12px; background: #2D2D2D; border-bottom: 1px solid #3A3A3A;
}
.dot { width: 10px; height: 10px; border-radius: 50%; }
.dot.r { background: #FF5F57; } .dot.y { background: #FEBC2E; } .dot.g { background: #28C840; }
.tabs { display: flex; gap: 4px; margin-left: 10px; }
.tab {
  font-size: 11.5px; color: #B0B0B0; background: #3C3C3C; border-radius: 6px 6px 0 0;
  padding: 5px 12px; border: 1px solid #4A4A4A; border-bottom: none;
}
.tab.on { background: #1E1E1E; color: #F3F3F3; font-weight: 700; }
.badge {
  margin-left: auto; font-size: 11px; color: #9CA3AF;
  background: #252526; border: 1px solid #3A3A3A; border-radius: 6px; padding: 3px 8px;
}
.body {
  padding: 16px 18px 20px;
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 14.5px; line-height: 1.55; color: #CCCCCC; min-height: 160px;
}
.prompt { color: #4EC9B0; }
.path { color: #DCDCAA; }
.cmd { color: #F3F3F3; }
.out { color: #D4D4D4; margin-top: 2px; }
.hl {
  display: inline-block; background: rgba(3,199,90,.28);
  outline: 2px solid #03C75A; border-radius: 4px; padding: 1px 6px;
  color: #E8FFE8; font-weight: 800; letter-spacing: 0.02em;
}
.hl.soft {
  background: rgba(3,199,90,.12); outline: none; font-weight: 700; color: #C8F5D8;
}
.cursor {
  display: inline-block; width: 8px; height: 1.05em; background: #AEAFAD;
  vertical-align: text-bottom; margin-left: 2px; opacity: .85;
}
.note { text-align: center; margin-top: 12px; font-size: 12.5px; color: #6B7280; }
"""


def panel(*, highlight: bool = True) -> str:
    ver_cls = "hl" if highlight else "hl soft"
    return f"""
  <div class="win" id="panel-git">
    <div class="chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="tabs">
        <div class="tab on">터미널</div>
        <div class="tab">출력</div>
      </div>
      <div class="badge">Cursor · PowerShell</div>
    </div>
    <div class="body">
      <div><span class="prompt">PS</span> <span class="path">C:\\Users\\user\\python\\systemtrading-cheoeum-gongbu&gt;</span>
        <span class="cmd">git --version</span></div>
      <div class="out">git version <span class="{ver_cls}">{VER_NUM}</span></div>
      <div><span class="prompt">PS</span> <span class="path">C:\\Users\\user\\python\\systemtrading-cheoeum-gongbu&gt;</span><span class="cursor"></span></div>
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
  <p class="page-title"><strong>[그림 A-2] 깃 설치 확인</strong><br/>
    Cursor 터미널 · git --version · 버전 숫자</p>
  {panel(highlight=highlight)}
  <p class="note">버전 숫자가 보이면 준비 끝. (이 PC: {VERSION_LINE})</p>
"""
    return wrap("그림 A-2 깃 설치 확인", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_A_2_panel_git.html").write_text(
        wrap("깃 설치 확인", panel(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_A_2_panel_git_plain.html").write_text(
        wrap("깃 설치 확인(원본)", panel(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"확인: {VERSION_LINE}")
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
