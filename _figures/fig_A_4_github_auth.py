# [그림 A-4] 첫 push 때 뜨는 깃허브 로그인 승인 창
# 실행: python _figures/fig_A_4_github_auth.py
# 'Sign in with your browser' 창과 브라우저 승인 화면. 강조: 승인 버튼.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_A_4_github_auth.html"
OUT_PLAIN = OUT_DIR / "fig_A_4_github_auth_plain.html"

GREEN = "#03C75A"
GH_DARK = "#24292F"
GH_BTN = "#2DA44E"
TEXT = "#1E1E23"
GRAY = "#6B7280"

CSS = f"""
* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 22px 16px 28px; background: #EEF1F4;
  font-family: "Pretendard", "Apple SD Gothic Neo", "Malgun Gothic", "Segoe UI", sans-serif;
  color: {TEXT};
}}
body.solo {{ padding: 16px; background: transparent; }}
.page-title {{
  text-align: center; font-size: 15px; color: #6B7280;
  margin: 0 0 14px; font-weight: 600;
}}
.page-title strong {{ color: {TEXT}; font-size: 18px; }}
.split {{
  display: grid; grid-template-columns: 1fr 1.15fr; gap: 16px;
  max-width: 1040px; margin: 0 auto; align-items: start;
}}
.lbl {{
  display: inline-block; font-size: 11.5px; font-weight: 700; color: {GRAY};
  margin-bottom: 6px; letter-spacing: 0.02em;
}}
/* ── Windows credential / GitHub Login dialog ── */
.dlg {{
  background: #F3F3F3; border-radius: 8px; border: 1px solid #C8C8C8;
  box-shadow: 0 12px 32px rgba(15,23,42,.18); overflow: hidden;
  max-width: 420px;
}}
.dlg-titlebar {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 12px; background: #fff; border-bottom: 1px solid #E5E5E5;
  font-size: 12.5px; font-weight: 600; color: #323130;
}}
.dlg-titlebar .x {{ color: #605E5C; font-size: 14px; font-weight: 500; }}
.dlg-body {{
  padding: 22px 24px 18px; background: #fff; text-align: center;
}}
.octo {{
  width: 48px; height: 48px; margin: 0 auto 12px;
  background: {GH_DARK}; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
}}
.octo svg {{ width: 28px; height: 28px; fill: #fff; }}
.dlg-body h2 {{
  margin: 0 0 6px; font-size: 16px; font-weight: 700; color: #24292F;
}}
.dlg-body p {{
  margin: 0 0 18px; font-size: 12.5px; color: #57606A; line-height: 1.45;
}}
.btn-browser {{
  display: block; width: 100%; border: none; border-radius: 6px;
  padding: 10px 14px; font-size: 13.5px; font-weight: 700;
  background: {GH_DARK}; color: #fff; margin-bottom: 10px;
}}
.btn-browser.hl {{
  box-shadow: 0 0 0 3px rgba(3,199,90,.45);
  outline: 2px solid {GREEN};
}}
.btn-code {{
  display: block; width: 100%; border: 1px solid #D0D7DE; border-radius: 6px;
  padding: 9px 14px; font-size: 13px; font-weight: 600;
  background: #F6F8FA; color: #24292F;
}}
.dlg-foot {{
  padding: 10px 16px 14px; background: #F6F8FA; border-top: 1px solid #E5E5E5;
  font-size: 11.5px; color: #57606A; text-align: center;
}}

/* ── Browser authorize page ── */
.browser {{
  background: #fff; border-radius: 12px; border: 1px solid #D5DAE0;
  box-shadow: 0 10px 28px rgba(15,23,42,.12); overflow: hidden;
}}
.b-chrome {{
  display: flex; align-items: center; gap: 7px;
  padding: 8px 12px; background: #F3F4F6; border-bottom: 1px solid #E5E7EB;
}}
.dot {{ width: 10px; height: 10px; border-radius: 50%; }}
.dot.r {{ background: #FF5F57; }} .dot.y {{ background: #FEBC2E; }} .dot.g {{ background: #28C840; }}
.url {{
  flex: 1; margin-left: 6px; background: #fff; border: 1px solid #E5E7EB;
  border-radius: 6px; padding: 4px 10px; font-size: 11.5px; color: #6B7280;
}}
.b-body {{
  padding: 28px 28px 24px; max-width: 420px; margin: 0 auto;
}}
.gh-logo {{
  display: flex; align-items: center; justify-content: center; gap: 8px;
  margin-bottom: 18px; font-weight: 700; font-size: 15px; color: {GH_DARK};
}}
.gh-logo svg {{ width: 28px; height: 28px; fill: {GH_DARK}; }}
.card {{
  border: 1px solid #D0D7DE; border-radius: 12px; padding: 20px 20px 16px;
  background: #fff;
}}
.card h1 {{
  margin: 0 0 8px; font-size: 20px; font-weight: 700; color: {GH_DARK};
  letter-spacing: -0.02em;
}}
.card .who {{
  font-size: 13px; color: #57606A; margin-bottom: 14px; line-height: 1.45;
}}
.card .who b {{ color: {GH_DARK}; }}
.perms {{
  background: #F6F8FA; border: 1px solid #D8DEE4; border-radius: 8px;
  padding: 10px 12px; font-size: 12.5px; color: #24292F; margin-bottom: 16px;
  line-height: 1.5;
}}
.perms li {{ margin: 2px 0 2px 14px; }}
.btn-auth {{
  display: block; width: 100%; border: 1px solid rgba(27,31,36,.15);
  border-radius: 6px; padding: 11px 14px; font-size: 14px; font-weight: 700;
  background: {GH_BTN}; color: #fff; text-align: center;
}}
.btn-auth.hl {{
  box-shadow: 0 0 0 3px rgba(45,164,78,.45);
  outline: 2px solid {GREEN};
}}
.btn-cancel {{
  display: block; width: 100%; margin-top: 8px; border: 1px solid #D0D7DE;
  border-radius: 6px; padding: 9px 14px; font-size: 13px; font-weight: 600;
  background: #F6F8FA; color: #24292F; text-align: center;
}}
.note {{
  text-align: center; margin-top: 12px; font-size: 12.5px; color: {GRAY};
}}
"""

OCTO = """<svg viewBox="0 0 16 16" xmlns="http://www.w3.org/2000/svg"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>"""


def panel_signin(*, highlight: bool = True) -> str:
    btn = "btn-browser hl" if highlight else "btn-browser"
    return f"""
  <div class="dlg" id="panel-signin">
    <div class="dlg-titlebar">
      <span>GitHub Login — Sign in with your browser</span>
      <span class="x">✕</span>
    </div>
    <div class="dlg-body">
      <div class="octo">{OCTO}</div>
      <h2>Sign in with your browser</h2>
      <p>첫 push 때 Git이 GitHub 로그인을 요청한다.<br/>브라우저에서 한 번 승인하면 다시 묻지 않는다.</p>
      <button class="{btn}">Sign in with your browser</button>
      <button class="btn-code">Sign in with a code instead</button>
    </div>
    <div class="dlg-foot">Git Credential Manager · github.com</div>
  </div>"""


def panel_browser(*, highlight: bool = True) -> str:
    auth = "btn-auth hl" if highlight else "btn-auth"
    return f"""
  <div class="browser" id="panel-browser">
    <div class="b-chrome">
      <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <div class="url">https://github.com/login/oauth/authorize?…</div>
    </div>
    <div class="b-body">
      <div class="gh-logo">{OCTO} GitHub</div>
      <div class="card">
        <h1>Authorize Git Credential Manager</h1>
        <div class="who">
          <b>Git Credential Manager</b> by GitHub wants to access your account
          <b>내아이디</b>
        </div>
        <ul class="perms">
          <li>Read and write access to code</li>
          <li>Access user email addresses (read-only)</li>
        </ul>
        <button class="{auth}">Authorize GitHub</button>
        <button class="btn-cancel">Cancel</button>
      </div>
    </div>
  </div>"""


def panel(*, highlight: bool = True) -> str:
    return f"""
  <div class="split" id="panel-auth">
    <div>
      <div class="lbl">① Sign in with your browser</div>
      {panel_signin(highlight=highlight)}
    </div>
    <div>
      <div class="lbl">② 브라우저 승인 화면</div>
      {panel_browser(highlight=highlight)}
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
  <p class="page-title"><strong>[그림 A-4] 첫 push 때 뜨는 깃허브 로그인 승인 창</strong><br/>
    Sign in with your browser · Authorize 버튼</p>
  {panel(highlight=highlight)}
  <p class="note">브라우저에서 승인하면 Cursor 터미널의 push가 이어서 진행된다.</p>
"""
    return wrap("그림 A-4 깃허브 승인", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_A_4_panel_signin.html").write_text(
        wrap("Sign in", panel_signin(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_A_4_panel_signin_plain.html").write_text(
        wrap("Sign in(원본)", panel_signin(highlight=False), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_A_4_panel_browser.html").write_text(
        wrap("Authorize", panel_browser(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_A_4_panel_browser_plain.html").write_text(
        wrap("Authorize(원본)", panel_browser(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
