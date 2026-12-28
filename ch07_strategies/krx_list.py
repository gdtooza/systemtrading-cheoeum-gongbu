# Chapter 7 사례 ⑤ — 성장주 스크리너 1단계 (부록 D 78)
# 프롬프트: "FinanceDataReader로 코스피·코스닥 전체 상장 종목의 종목코드와 종목명을 가져오는 코드 짜줘."
import FinanceDataReader as fdr


def krx_list():
    df = fdr.StockListing("KRX")
    df = df[df["Market"].isin(["KOSPI", "KOSDAQ"])].sort_values("Marcap", ascending=False)      # 시가총액 큰 순
    return df.rename(columns={"Code": "종목코드", "Name": "종목명", "Market": "시장"})[["종목코드", "종목명", "시장"]]


if __name__ == "__main__":
    df = krx_list()
    print(df.head(), f"\n총 {len(df)}종목")
