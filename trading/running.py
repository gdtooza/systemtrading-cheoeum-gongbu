# 조건 지켜보기(main.py)를 두 개 켜지 않게 막기
# 엔진이 도는 동안 state/engine.lock을 잠가 둔다. 프로그램이 꺼지거나 멈추면 윈도우·리눅스가 알아서 풀어 준다.
import os
import time
from pathlib import Path

잠금파일 = Path(__file__).resolve().parent / "state" / "engine.lock"
_연파일 = None                             # 이 프로그램이 잠갔으면 열어 둔 파일


def 잠그기(기다릴초: float = 1) -> bool:
    """잠갔거나 이 프로그램이 벌써 잠가 뒀으면 True. 다른 프로그램이 이미 잠갔으면 False."""
    global _연파일
    if _연파일:
        return True
    잠금파일.parent.mkdir(exist_ok=True)
    f = open(잠금파일, "a+b")
    끝 = time.monotonic() + 기다릴초
    while True:
        try:
            if os.name == "nt":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _연파일 = f
            return True
        except OSError:
            if time.monotonic() >= 끝:
                f.close()
                return False
            time.sleep(0.2)


def 풀기():
    global _연파일
    if _연파일:
        _연파일.close()                     # 파일을 닫으면 잠금도 풀린다
        _연파일 = None
