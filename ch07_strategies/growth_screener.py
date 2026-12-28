# Chapter 7 사례 ⑤ — 3개년 펀더멘탈 성장주 스크리너 (부록 D 80·81)
# 프롬프트: "위 함수들을 써서 KRX 전체 종목을 돌면서 조건을 통과한 종목만 growth_screener.csv로 저장하는 코드 짜줘.
#           진행 상황도 출력하고, 호출 사이에 0.05초 쉬게 해줘."
# 조건 (본문 그대로):
#  1) 매출액   전전기 < 전기 < 당기
#  2) 영업이익 전전기 < 전기 < 당기
#  3) ROE(당기순이익 ÷ 자본총계) 전전기 ≤ 전기 ≤ 당기   + 본문 팁: 3년 모두 순이익 0 이상 (흑자전환 착시 제거)
# 처음엔 코스피만, 혹은 200종목만 잘라서 테스트하자:  python growth_screener.py 200
import sys
import time

import pandas as pd

from dart_financials import get_3years
from krx_list import krx_list


def 통과(d: dict) -> bool:
    try:
        매출, 영업, 순익, 자본 = d["매출액"], d["영업이익"], d["당기순이익"], d["자본총계"]
        if None in 매출 + 영업 + 순익 + 자본:
            return False
        roe = [n / e for n, e in zip(순익, 자본)]
        return (매출[0] < 매출[1] < 매출[2] and 영업[0] < 영업[1] < 영업[2]
                and roe[0] <= roe[1] <= roe[2] and min(순익) >= 0)
    except (TypeError, KeyError, ZeroDivisionError):
        return False


def 찾기(저장경로, 종목수: int | None = None, 최소ROE: float = 0, 진행=None) -> pd.DataFrame:
    """시가총액이 큰 순서로 종목수만큼 보고, 조건을 통과한 종목을 저장한다. 종목수가 None이면 전체."""
    krx = krx_list()
    if 종목수:
        krx = krx.head(종목수)
    통과종목 = []
    for i, r in enumerate(krx.itertuples(), 1):
        d = get_3years(r.종목코드)
        if d and 통과(d) and d["당기순이익"][2] / d["자본총계"][2] * 100 >= 최소ROE:
            통과종목.append({"종목코드": r.종목코드, "종목명": r.종목명, "시장": r.시장, "기준연도": d["기준연도"],
                         "매출액(당기)": d["매출액"][2], "영업이익(당기)": d["영업이익"][2],
                         "ROE(당기,%)": round(d["당기순이익"][2] / d["자본총계"][2] * 100, 1)})
        if 진행:
            진행(i, len(krx), len(통과종목))
        elif i % 100 == 0:
            print(f"{i}/{len(krx)} 진행, 통과 {len(통과종목)}")
        time.sleep(0.05)
    칸 = ["종목코드", "종목명", "시장", "기준연도", "매출액(당기)", "영업이익(당기)", "ROE(당기,%)"]
    out = pd.DataFrame(통과종목, columns=칸)
    out.to_csv(저장경로, index=False, encoding="utf-8-sig")
    return out


if __name__ == "__main__":
    out = 찾기("growth_screener.csv", int(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(f"통과 {len(out)}종목 → growth_screener.csv. 정한 조건으로 거른 결과다. 추천 목록이 아니다. "
          "마지막 확인은 사람이 한다(Chapter 2).")
