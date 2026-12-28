# Chapter 7 사례 ① — 거래대금 상위 스크리너 (대시보드와 명령줄에서 같이 쓴다)
# 프롬프트:
#  "아래는 LS증권 t1463(거래대금 상위) API 문서야. 앞서 만든 토큰 발급 함수(get_token)를 그대로 쓰고, 코스피 거래대금 상위 100종목을
#   받아오는 코드를 짜줘. 관리종목은 빼고, 등락률 높은 순으로 정렬해서 screen_result.csv에 저장해줘. 종목코드는 문자열(dtype=str)로 다뤄줘."
#   → 저장소 코드는 거래대금 순위대로 둔다.
# 서버에 올리는 trading 폴더 안에 둔다(대시보드 스크리닝 화면이 이 파일을 쓴다).
import time
from pathlib import Path

import pandas as pd

from ls_api import call, 이름_정리

HERE = Path(__file__).resolve().parent
시장코드 = {"전체": "0", "코스피": "1", "코스닥": "2"}
관리종목_제외 = 128          # t1463 대상제외값 0x80 = 관리종목


def top_value(시장: str = "전체", n: int = 100) -> pd.DataFrame:
    rows, idx, tr_cont = [], 0, "N"
    while len(rows) < n:
        body = {"t1463InBlock": {"gubun": 시장코드[시장], "jnilgubun": "0", "jc_num": 관리종목_제외, "sprice": 0,
                                 "eprice": 0, "volume": 0, "idx": idx, "jc_num2": 0, "exchgubun": "K"}}
        data, hdr = call("/stock/high-item", "t1463", body, tr_cont=tr_cont, return_headers=True)
        if not data:
            break
        rows += data.get("t1463OutBlock1") or []
        idx = (data.get("t1463OutBlock") or {}).get("idx", 0)
        if hdr.get("tr_cont") != "Y" or not idx:
            break
        tr_cont = "Y"
        time.sleep(1)
    df = pd.DataFrame(rows[:n])
    if df.empty:
        return df
    df = df.rename(columns={"shcode": "종목코드", "hname": "종목명", "price": "현재가", "diff": "등락률",
                            "value": "거래대금", "volume": "거래량"})
    df["종목코드"] = df["종목코드"].astype(str).str.zfill(6)
    df["종목명"] = df["종목명"].map(이름_정리)
    df["등락률"] = df["등락률"].astype(float)
    df["거래대금순위"] = range(1, len(df) + 1)
    return df[["종목코드", "종목명", "현재가", "등락률", "거래대금", "거래대금순위"]]


def run(시장: str = "전체", n: int = 100) -> pd.DataFrame:
    df = top_value(시장, n)
    if df.empty:
        return df
    df.to_csv(HERE / "screen_result.csv", index=False, encoding="utf-8-sig")
    return df


if __name__ == "__main__":
    import sys
    r = run(sys.argv[1] if len(sys.argv) > 1 else "전체")
    print(r.head(30).to_string(index=False))
    print(f"\n{len(r)}종목 → screen_result.csv")
    print("정한 조건으로 계산한 순서다. 추천 목록이 아니다.")
