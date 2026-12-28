# 대시보드 화면(pages/*.py) 공통 준비: 경로, 페이지 설정, 비밀번호
# 저장소를 통째로 내려받아(git clone) trading 폴더에서 `streamlit run dashboard.py` 하면
# ch05·ch07 폴더의 계산 코드도 화면에서 같이 쓴다.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent           # trading
ROOT = HERE.parent
CH05 = ROOT / "ch05_python_basics"
CH08 = ROOT / "ch07_strategies"
for p in (HERE, CH05, CH08):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def setup(title: str, caption: str = ""):
    import streamlit as st
    import theme
    from auth import require_password
    from nav import 이음, 흐름
    try:
        st.set_page_config(page_title=title, page_icon="📈", layout="wide")
    except st.errors.StreamlitAPIException:
        pass  # 입구(dashboard.py)에서 이미 정했다
    require_password()
    theme.apply()
    st.title(title)
    if caption:
        st.caption(caption)
    if title in 흐름:
        이음(title)
    return st


def 관심종목_편집칸() -> dict:
    """관심종목 표의 칸 설명. 새 줄의 숫자 칸은 비어 있고, 숫자는 직접 넣는다."""
    import streamlit as st
    from strategy_pullback import 새종목, 엔벨롭하단, 이평선
    칸 = st.column_config
    return {
        "종목명": 칸.TextColumn("종목명", help="이름을 쓰면 종목코드가 자동으로 채워진다. 국내 주식과 ETF만 된다."),
        "종목코드": 칸.TextColumn("종목코드", max_chars=6, help="비워 두면 종목명으로 찾는다. 직접 써도 된다."),
        "매수기준": 칸.SelectboxColumn("매수기준", options=[이평선, 엔벨롭하단], default=새종목["매수기준"], required=True,
                                   help="이평선: 이동평균선까지 내려왔는지 본다. 엔벨롭 하단: 이동평균선보다 폭(%)만큼 더 내려왔는지 본다."),
        "기간": 칸.NumberColumn("기간(일)", min_value=1, max_value=240, step=1, format="%d",
                              help="며칠 평균인지. 20이면 20일 이동평균선이다. 5, 7, 10, 15, 20, 60처럼 원하는 숫자를 넣는다."),
        "엔벨롭폭": 칸.NumberColumn("엔벨롭 폭(%)", min_value=0.1, max_value=99.0, step=1.0, format="%g",
                               help="매수기준이 '엔벨롭 하단'일 때만 쓴다. 기간 20, 폭 20이면 20일선보다 20% 아래다."),
        "목표수익률": 칸.NumberColumn("목표수익률(%)", min_value=0.1, step=0.5, format="%g",
                                help="산 값보다 이만큼 오르면 익절 조건에 닿은 것으로 본다."),
        "손절률": 칸.NumberColumn("손절률(%)", min_value=0.1, step=0.5, format="%g",
                              help="양수로 넣는다. 5면 산 값보다 5% 내려갔을 때 손절 조건에 닿은 것으로 본다."),
        "투입금액": 칸.NumberColumn("투입금액(원)", min_value=0, step=10000, format="%d",
                               help="이 금액으로 몇 주를 살 수 있는지 계산할 때 쓴다."),
        "매수상태": 칸.SelectboxColumn("매수상태", options=["대기", "보유"], default="대기",
                                   help="엔진은 이 칸을 바꾸지 않는다. '대기'인 종목만 매수 조건을 본다."),
        "매도상태": 칸.SelectboxColumn("매도상태", options=["대기", "매도"], default="대기",
                                   help="엔진은 이 칸을 바꾸지 않는다. '매도'로 바꾸면 익절·손절 조건을 보지 않는다."),
    }


def watchlist_검사(df):
    """watchlist.csv에 저장하기 전에 본다. (정리한 표, 문제 목록)을 돌려준다. 문제가 있으면 저장하지 않는다.
    숫자 칸은 비워 둔 채 저장해도 된다. 빈 칸이 있는 종목은 엔진과 화면이 계산하지 않는다."""
    import pandas as pd
    from strategy_pullback import 엔벨롭하단, 이평선
    df = df.dropna(how="all").copy()                     # 손대지 않은 빈 줄은 뺀다
    문제 = []
    코드 = df["종목코드"].astype("string").str.strip()
    빈코드 = 코드.isna() | (코드 == "")
    if 빈코드.any():
        문제.append(f"종목코드가 빈 줄이 {int(빈코드.sum())}개 있다.")
    df["종목코드"] = 코드.fillna("").str.zfill(6).astype(object)
    df["종목명"] = df["종목명"].fillna(df["종목코드"])
    겹침 = df.loc[~빈코드 & df["종목코드"].duplicated(keep=False), "종목코드"].unique()
    if len(겹침):
        문제.append(f"같은 종목코드가 두 번 있다: {', '.join(겹침)}.")

    def 확인(나쁨, 말):
        줄 = df.loc[~빈코드 & 나쁨, "종목명"]
        if len(줄):
            문제.append(f"{말}: {', '.join(줄.astype(str))}.")

    확인(~df["매수기준"].isin([이평선, 엔벨롭하단]), "매수기준을 고르지 않았다")
    for 칸 in ("기간", "목표수익률", "손절률", "투입금액"):
        값 = pd.to_numeric(df[칸], errors="coerce")
        확인(값 <= 0, f"{칸}이(가) 0 이하다")
    기간 = pd.to_numeric(df["기간"], errors="coerce")
    확인((기간 > 240) | (기간 % 1 > 0), "기간은 240 이하의 정수로 넣는다")
    엔벨롭 = df["매수기준"] == 엔벨롭하단
    폭 = pd.to_numeric(df["엔벨롭폭"], errors="coerce")
    확인(엔벨롭 & ((폭 <= 0) | (폭 >= 100)), "엔벨롭 폭(%)은 0보다 크고 100보다 작아야 한다")
    df["엔벨롭폭"] = 폭.where(엔벨롭)                    # 이평선이면 쓰지 않으니 비운다
    for 칸 in ("매수상태", "매도상태"):                   # 비어 있으면 엔진이 그 종목을 건너뛴다
        df[칸] = df[칸].fillna("대기")
    return df, 문제


def 편집할_관심종목(키: str):
    """화면에서 고칠 표. 고치는 동안에는 처음 읽은 표를 그대로 쓴다. (다른 화면에서 파일을 바꿔도 고치던 내용이 사라지지 않게)
    돌려주는 값: (표, 편집기에 넣을 key)"""
    import streamlit as st
    from strategy_pullback import load_watchlist
    번호 = st.session_state.get(f"{키}_번호", 0)
    편집키 = f"{키}_{번호}"
    고치는중 = any((st.session_state.get(편집키) or {}).values()) or f"{키}_초안" in st.session_state
    if not 고치는중 or f"{키}_원본" not in st.session_state:
        st.session_state[f"{키}_원본"] = load_watchlist()
    return st.session_state[f"{키}_원본"], 편집키


def 편집_끝(키: str):
    """저장한 뒤 편집기를 비우고 파일을 새로 읽게 한다."""
    import streamlit as st
    st.session_state[f"{키}_번호"] = st.session_state.get(f"{키}_번호", 0) + 1
    st.session_state.pop(f"{키}_원본", None)
    st.session_state.pop(f"{키}_초안", None)


def 초안_두기(키: str, 표):
    """코드가 고친 표를 편집기에 다시 띄운다. 파일에는 아직 저장하지 않는다. 처음 읽은 표(원본)는 그대로 둔다."""
    import streamlit as st
    st.session_state[f"{키}_초안"] = 표
    st.session_state[f"{키}_번호"] = st.session_state.get(f"{키}_번호", 0) + 1


def 이름다듬기(이름) -> str:
    """띄어쓰기와 영어 대소문자가 달라도 같은 이름으로 본다."""
    return "".join(str(이름).split()).casefold()


def 종목명단() -> dict:
    """{종목명: 종목코드}. 국내 주식과 ETF. 받지 못하면 오류를 그대로 낸다."""
    import FinanceDataReader as fdr
    주식, ETF = fdr.StockListing("KRX"), fdr.StockListing("ETF/KR")
    return {**dict(zip(ETF["Name"], ETF["Symbol"].astype(str))), **dict(zip(주식["Name"], 주식["Code"].astype(str)))}


def 명단_미리받기():
    """화면을 열 때 뒤에서 명단을 받아 둔다. 처음에는 몇 초 걸려서, 이름을 쓴 다음에 받으면 그사이 입력한 내용이 사라질 수 있다.
    쓸 때는 돌려받은 것의 .result()를 부른다. 12시간마다 새로 받는다."""
    from concurrent.futures import ThreadPoolExecutor
    import streamlit as st

    @st.cache_resource(ttl=43200, show_spinner=False)
    def 받는중():
        return ThreadPoolExecutor(1).submit(종목명단)

    일 = 받는중()
    if 일.done() and 일.exception():             # 지난번에 못 받았으면 다시 받는다
        받는중.clear()
        일 = 받는중()
    return 일


def 코드_없는_줄(표):
    """종목명은 썼는데 종목코드가 빈 줄"""
    def 빔(칸):
        return 표[칸].isna() | (표[칸].astype("string").str.strip().fillna("") == "")
    return 빔("종목코드") & ~빔("종목명")


def 코드_채우기(표, 명단: dict):
    """종목명으로 빈 종목코드를 채운다. (채운 표, 채운 개수, 못 찾은 이름의 안내 목록)을 돌려준다.
    이름이 똑같을 때만 채운다. 비슷한 이름은 짐작해서 넣지 않고 후보로 보여 준다."""
    표 = 표.reset_index(drop=True).copy()
    찾기 = {이름다듬기(이름): (이름, 코드) for 이름, 코드 in 명단.items()}
    채움, 못찾음 = 0, []
    for i in 표.index[코드_없는_줄(표)]:
        쓴이름 = str(표.loc[i, "종목명"]).strip()
        키 = 이름다듬기(쓴이름)
        if 키 in 찾기:
            표.loc[i, "종목명"], 표.loc[i, "종목코드"] = 찾기[키]
            채움 += 1
            continue
        후보 = sorted((v for k, v in 찾기.items() if 키 in k), key=lambda v: len(v[0]))[:5]
        못찾음.append(f"'{쓴이름}'과(와) 이름이 같은 종목이 없다."
                   + (f" 혹시: {', '.join(f'{이름}({코드})' for 이름, 코드 in 후보)}" if 후보 else ""))
    return 표, 채움, 못찾음


def 그사이_바뀐_것_지키기(원본, 편집, 지금):
    """화면을 연 뒤 파일이 바뀌었을 수 있다. 사람이 고치지 않은 매수·매도상태는 지금 파일의 값을 쓰고,
    그사이 다른 화면에서 추가한 종목도 남긴다."""
    import pandas as pd
    결과 = 편집.copy()
    원본, 지금값 = 원본.set_index("종목코드"), 지금.set_index("종목코드")
    for i, r in 결과.iterrows():
        code = r["종목코드"]
        if code not in 원본.index or code not in 지금값.index:
            continue
        for 칸 in ("매수상태", "매도상태"):
            if r[칸] == 원본.loc[code, 칸]:
                결과.loc[i, 칸] = 지금값.loc[code, 칸]
    새로생김 = 지금[~지금["종목코드"].isin(원본.index) & ~지금["종목코드"].isin(결과["종목코드"])]
    return pd.concat([결과, 새로생김], ignore_index=True) if len(새로생김) else 결과


def 관심종목에_추가(고른) -> int:
    """고른 종목(종목코드·종목명)을 watchlist.csv에 넣는다. 숫자 칸은 비워 둔다. 이미 있는 종목은 건너뛴다. 넣은 개수를 돌려준다."""
    import pandas as pd
    from strategy_pullback import load_watchlist, save_watchlist, 새종목
    wl = load_watchlist()
    새 = [{"종목코드": str(r.종목코드).zfill(6), "종목명": r.종목명, **새종목}
         for r in 고른.itertuples() if str(r.종목코드).zfill(6) not in set(wl["종목코드"])]
    if 새:
        save_watchlist(pd.DataFrame(wl.to_dict("records") + 새, columns=wl.columns))
    return len(새)


def need(path: Path, 안내: str) -> bool:
    """필요한 폴더가 없으면 안내를 띄운다(서버에 trading 폴더만 올렸을 때)."""
    import streamlit as st
    if path.exists():
        return True
    st.warning(f"{path.name} 폴더가 없다. {안내} 저장소 전체를 내려받아(git clone) 쓰면 된다.")
    return False
