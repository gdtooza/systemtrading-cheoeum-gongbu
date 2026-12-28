# [그림 7-16] 파일질라에 키 파일 등록하고 서버 접속 정보 넣기
# 실행: python _figures/fig_7_16_filezilla_setup.py
# ① 편집→설정→SFTP→키 파일 추가  ② 사이트 관리자 SFTP·호스트·포트22·키 파일. 강조: 입력칸.
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_HTML = OUT_DIR / "fig_7_16_filezilla_setup.html"
OUT_PLAIN = OUT_DIR / "fig_7_16_filezilla_setup_plain.html"

GREEN = "#03C75A"
FZ = "#A0C0E0"  # FileZilla-ish title bar blue-gray
TEXT = "#1E1E23"
GRAY = "#6B7280"
LINE = "#C0C0C0"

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
.split {{
  display: grid; grid-template-columns: 1fr 1.15fr; gap: 16px;
  max-width: 1080px; margin: 0 auto; align-items: start;
}}
.lbl {{
  font-size: 12px; font-weight: 700; color: {GRAY}; margin-bottom: 6px;
}}
.win {{
  background: #F0F0F0; border: 1px solid #8A8A8A; border-radius: 4px;
  box-shadow: 0 10px 28px rgba(15,23,42,.14); overflow: hidden;
}}
.titlebar {{
  display: flex; align-items: center; justify-content: space-between;
  background: linear-gradient(#E8E8E8, #D0D0D0); border-bottom: 1px solid #A0A0A0;
  padding: 6px 10px; font-size: 12.5px; font-weight: 600;
}}
.titlebar .x {{ color: #555; font-weight: 500; }}
.body {{ padding: 12px 14px 14px; background: #F8F8F8; }}
.tree {{
  display: flex; gap: 10px; min-height: 260px;
}}
.tree-left {{
  width: 150px; background: #fff; border: 1px solid {LINE}; border-radius: 2px;
  padding: 8px; font-size: 12px; line-height: 1.7;
}}
.tree-left .on {{ background: #D6E8FF; font-weight: 700; padding: 1px 4px; border-radius: 2px; }}
.tree-right {{
  flex: 1; background: #fff; border: 1px solid {LINE}; border-radius: 2px; padding: 10px 12px;
}}
.tree-right h3 {{ margin: 0 0 8px; font-size: 13px; }}
.tree-right p {{ margin: 0 0 10px; font-size: 12px; color: #444; line-height: 1.45; }}
.keys {{
  border: 1px solid {LINE}; min-height: 70px; padding: 8px; margin-bottom: 10px;
  font-family: Consolas, monospace; font-size: 12px; background: #FAFAFA;
}}
.keys.hl {{ outline: 2px solid {GREEN}; box-shadow: 0 0 0 3px rgba(3,199,90,.25); }}
.btns {{ display: flex; gap: 6px; justify-content: flex-end; }}
.btn {{
  border: 1px solid #8A8A8A; background: #E8E8E8; border-radius: 3px;
  padding: 4px 12px; font-size: 12px;
}}
.btn.primary {{ background: #D0E4FF; }}
.btn.hl {{ outline: 2px solid {GREEN}; box-shadow: 0 0 0 2px rgba(3,199,90,.3); font-weight: 700; }}

/* Site Manager */
.sm {{ display: flex; gap: 10px; min-height: 300px; }}
.sm-left {{
  width: 160px; background: #fff; border: 1px solid {LINE}; padding: 8px; font-size: 12px;
}}
.sm-left .folder {{ font-weight: 700; margin-bottom: 4px; }}
.sm-left .site {{ padding: 2px 4px; }}
.sm-left .site.on {{ background: #D6E8FF; font-weight: 700; }}
.sm-right {{ flex: 1; background: #fff; border: 1px solid {LINE}; padding: 10px 12px; }}
.tabs {{ display: flex; gap: 2px; border-bottom: 1px solid {LINE}; margin-bottom: 12px; }}
.tab {{ padding: 5px 10px; font-size: 12px; color: #555; background: #E8E8E8; border: 1px solid {LINE}; border-bottom: none; }}
.tab.on {{ background: #fff; font-weight: 700; color: {TEXT}; }}
.field {{ display: grid; grid-template-columns: 110px 1fr; gap: 6px 8px; align-items: center; margin-bottom: 8px; font-size: 12.5px; }}
.field label {{ color: #333; font-weight: 600; }}
.field .box {{
  border: 1px solid #8A8A8A; background: #fff; border-radius: 2px;
  padding: 5px 8px; font-size: 12.5px; min-height: 26px;
}}
.field .box.hl {{
  outline: 2px solid {GREEN}; box-shadow: 0 0 0 2px rgba(3,199,90,.28); font-weight: 700;
}}
.sm-foot {{ display: flex; justify-content: flex-end; gap: 6px; margin-top: 14px; }}
.note {{ text-align: center; margin-top: 12px; font-size: 12.5px; color: {GRAY}; }}
"""


def panel_sftp(*, highlight: bool = True) -> str:
    keys_cls = "keys hl" if highlight else "keys"
    add_cls = "btn primary hl" if highlight else "btn primary"
    return f"""
  <div class="win" id="panel-sftp">
    <div class="titlebar"><span>설정 — FileZilla</span><span class="x">✕</span></div>
    <div class="body">
      <div class="tree">
        <div class="tree-left">
          <div>연결</div>
          <div>전송</div>
          <div>인터페이스</div>
          <div class="on">SFTP</div>
          <div>파일 편집</div>
          <div>전송 모드</div>
        </div>
        <div class="tree-right">
          <h3>SFTP</h3>
          <p>공개키 인증에 쓸 개인키를 등록한다.<br/>
          <b>편집 → 설정 → SFTP → 키 파일 추가</b></p>
          <div class="{keys_cls}">C:\\Users\\user\\.ssh\\gcp_trading<br/>
          <span style="color:#666">유형: SSH-2 RSA · 비트: 3072</span></div>
          <div class="btns">
            <button class="{add_cls}">키 파일 추가…</button>
            <button class="btn">키 파일 제거</button>
          </div>
        </div>
      </div>
      <div class="sm-foot"><button class="btn primary">확인</button><button class="btn">취소</button></div>
    </div>
  </div>"""


def panel_site(*, highlight: bool = True) -> str:
    hl = "box hl" if highlight else "box"
    return f"""
  <div class="win" id="panel-site">
    <div class="titlebar"><span>사이트 관리자</span><span class="x">✕</span></div>
    <div class="body">
      <div class="sm">
        <div class="sm-left">
          <div class="folder">내 사이트</div>
          <div class="site on">GCP trading</div>
          <div class="site">백업</div>
        </div>
        <div class="sm-right">
          <div class="tabs">
            <div class="tab on">일반</div>
            <div class="tab">고급</div>
            <div class="tab">전송 설정</div>
          </div>
          <div class="field"><label>프로토콜:</label><div class="{hl}">SFTP — SSH File Transfer Protocol ▾</div></div>
          <div class="field"><label>호스트:</label><div class="{hl}">34.64.xxx.xxx</div></div>
          <div class="field"><label>포트:</label><div class="{hl}">22</div></div>
          <div class="field"><label>로그온 유형:</label><div class="{hl}">키 파일 ▾</div></div>
          <div class="field"><label>사용자:</label><div class="{hl}">본인계정</div></div>
          <div class="field"><label>키 파일:</label><div class="{hl}">C:\\Users\\user\\.ssh\\gcp_trading</div></div>
        </div>
      </div>
      <div class="sm-foot">
        <button class="btn primary">연결</button>
        <button class="btn">확인</button>
        <button class="btn">취소</button>
      </div>
    </div>
  </div>"""


def panel(*, highlight: bool = True) -> str:
    return f"""
  <div class="split" id="panel-setup">
    <div>
      <div class="lbl">① 편집 → 설정 → SFTP → 키 파일 추가</div>
      {panel_sftp(highlight=highlight)}
    </div>
    <div>
      <div class="lbl">② 사이트 관리자 — SFTP · 호스트 · 포트 22 · 키 파일</div>
      {panel_site(highlight=highlight)}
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
  <p class="page-title"><strong>[그림 7-16] 파일질라에 키 파일 등록하고 서버 접속 정보 넣기</strong><br/>
    SFTP 키 등록 · 사이트 관리자 입력칸</p>
  {panel(highlight=highlight)}
  <p class="note">비밀키는 남에게 보내지 말고, GitHub에도 올리지 않는다.</p>
"""
    return wrap("그림 7-16 파일질라 설정", body)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(build(highlight=True), encoding="utf-8")
    OUT_PLAIN.write_text(build(highlight=False), encoding="utf-8")
    (OUT_DIR / "fig_7_16_panel_sftp.html").write_text(
        wrap("SFTP 키", panel_sftp(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_7_16_panel_sftp_plain.html").write_text(
        wrap("SFTP 키(원본)", panel_sftp(highlight=False), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_7_16_panel_site.html").write_text(
        wrap("사이트 관리자", panel_site(highlight=True), solo=True), encoding="utf-8"
    )
    (OUT_DIR / "fig_7_16_panel_site_plain.html").write_text(
        wrap("사이트 관리자(원본)", panel_site(highlight=False), solo=True), encoding="utf-8"
    )
    print(f"HTML: {OUT_HTML}")
    print(f"원본: {OUT_PLAIN}")
    if "--open" in sys.argv:
        webbrowser.open(OUT_HTML.as_uri())


if __name__ == "__main__":
    main()
