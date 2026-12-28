# ../trading 폴더의 모듈(get_token, get_price, get_holdings …)을 불러오기 위한 한 줄짜리 준비 파일
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "trading"))
