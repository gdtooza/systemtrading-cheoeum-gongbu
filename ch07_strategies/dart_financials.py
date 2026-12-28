# Chapter 7 사례 ⑤ — 성장주 스크리너 2단계 (부록 D 79)
# 프롬프트: "OpenDartReader로 삼성전자(005930)의 가장 최근 사업연도 재무제표를 받아서, 매출액·영업이익·당기순이익·자본총계의
#           당기·전기·전전기 값을 출력하는 코드 짜줘. 연결재무제표 우선으로. 기준 연도는 코드가 자동으로 정하게 해줘."
# OpenDART는 한 번 부르면 3개년(당기·전기·전전기)을 같이 준다. 처음 실행은 회사코드 목록을 받느라 조금 느리다.
import os
from datetime import date
from pathlib import Path

try:
    import OpenDartReader  # 예전 패키지명
except ImportError:
    from opendartreader import OpenDartReader  # pip 0.3+
from dotenv import load_dotenv

저장소 = Path(__file__).resolve().parent.parent
load_dotenv(저장소 / "trading" / ".env")   # trading 폴더의 .env
load_dotenv(저장소 / ".env")               # 저장소 맨 위의 .env (먼저 읽은 값이 우선)
계정 = ["매출액", "영업이익", "당기순이익", "자본총계"]
_dart = None


def dart():
    global _dart
    if _dart is None:
        _dart = OpenDartReader(os.getenv("DART_API_KEY"))
    return _dart


def _num(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None


def get_3years(종목코드: str) -> dict | None:
    """{'기준연도': 2025, '매출액': [전전기, 전기, 당기], ...}  사업보고서가 아직 없으면 그 전 해로."""
    for 연도 in (date.today().year - 1, date.today().year - 2):
        try:
            fs = dart().finstate(종목코드, 연도)            # 사업보고서(11011)
        except Exception:
            fs = None
        if fs is None or len(fs) == 0:
            continue
        for 구분 in ("CFS", "OFS"):                         # 연결 우선, 없으면 별도
            f = fs[fs["fs_div"] == 구분]
            if f.empty:
                continue
            out = {"기준연도": 연도, "재무구분": 구분}
            for 이름 in 계정:
                row = f[f["account_nm"] == 이름]
                if row.empty and 이름 == "매출액":
                    row = f[f["account_nm"].isin(["수익(매출액)", "영업수익"])]
                if row.empty and 이름 == "당기순이익":
                    row = f[f["account_nm"].isin(["당기순이익(손실)", "당기순이익(손실)(순손실)"])]
                if row.empty:
                    out[이름] = None
                    continue
                r = row.iloc[0]
                out[이름] = [_num(r["bfefrmtrm_amount"]), _num(r["frmtrm_amount"]), _num(r["thstrm_amount"])]
            return out
    return None


def 표로(d: dict) -> str:
    """터미널에 보기 좋게 — 백만 원 단위(DART·IR 표와 맞추기 쉽게)."""
    연 = d["기준연도"]
    줄 = [f"삼성전자 005930 · {d['재무구분']} · 기준연도 {연} (전전기 {연-2} / 전기 {연-1} / 당기 {연})",
         f"{'계정':8} {'전전기':>16} {'전기':>16} {'당기':>16}   (백만원)"]
    for 이름 in 계정:
        vals = d[이름]
        if not vals or any(v is None for v in vals):
            줄.append(f"{이름:8} {'-':>16} {'-':>16} {'-':>16}")
            continue
        a, b, c = vals
        줄.append(f"{이름:8} {a/1e6:>16,.0f} {b/1e6:>16,.0f} {c/1e6:>16,.0f}")
    return "\n".join(줄)


if __name__ == "__main__":
    d = get_3years("005930")
    if not d:
        raise SystemExit("재무제표를 못 받았다. DART_API_KEY와 네트워크를 확인하자.")
    print(표로(d))
