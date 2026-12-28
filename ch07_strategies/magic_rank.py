# Chapter 7 사례 ④ — 마법공식 3단계: 랭킹
# 프롬프트: "magic_financials.csv에서 두 가지 지표를 계산해줘. ①ROIC = EBIT ÷ 자본투하. ②Earning Yield = EBIT ÷ (시가총액 + 순차입금).
#           각각을 종목별로 순위 매기고, 두 순위의 합을 최종 순위로. 결과를 magic_ranking.csv로 저장하고 상위 30개를 출력해줘."
import pandas as pd


def rank(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    ev = df["시가총액"] + df["순차입금"].fillna(0)
    df["ROIC"] = df["EBIT"] / df["투하자본"]
    df["EarningYield"] = df["EBIT"] / ev
    df = df[(df["투하자본"] > 0) & (ev > 0) & df["EBIT"].notna()]
    df["ROIC순위"] = df["ROIC"].rank(ascending=False)
    df["EY순위"] = df["EarningYield"].rank(ascending=False)
    df["최종순위점수"] = df["ROIC순위"] + df["EY순위"]
    return df.sort_values("최종순위점수").reset_index(drop=True)


if __name__ == "__main__":
    fin = pd.read_csv("magic_financials.csv")
    univ = pd.read_csv("magic_universe.csv")[["티커", "종목명", "섹터"]]
    r = rank(fin).merge(univ, on="티커", how="left")
    r.to_csv("magic_ranking.csv", index=False, encoding="utf-8-sig")
    print(r.head(30)[["티커", "종목명", "섹터", "ROIC", "EarningYield", "최종순위점수"]].round(3).to_string())
    print("정한 조건으로 계산한 순서다. 추천 목록이 아니다.")
