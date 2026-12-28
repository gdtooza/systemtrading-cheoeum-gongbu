# Chapter 9 — 클라우드에서 24시간 돌리기

이 폴더는 서버 설정 파일이다. 코드가 아니라 '설정'이라 AI에게 받은 걸 그대로 복사해 쓰면 된다.

> 서버에서 돌려도 엔진은 조건 로그만 남긴다. 주문하지 않는다. 서버의 `.env`에도 모의투자용 앱키를 넣는다.

| 파일 | 하는 일 | 본문 |
|---|---|---|
| `setup_venv.sh` | 서버 시계를 한국 시간으로 맞추고, 파이썬·가상환경·라이브러리 설치 | Ch9 절 01 |
| `trading.service` | main.py를 서비스로 등록, 죽으면 자동 재시작 | Ch9 절 03 |
| `trading-start.timer` / `trading-stop.timer` / `trading-stop.service` | 평일 8시 시작, 20시 중지 | Ch9 절 03 |
| `crontab.txt` | 같은 일을 크론탭으로 할 때 | 부록 D 100 |
| `dashboard.service` | 대시보드를 서버에서 항상 켜 두기 (SSH 창을 닫아도 유지) | Ch9 절 04 |
| `sudoers_trading.txt` | 대시보드 버튼이 trading 서비스를 켜고 끌 수 있게 허락 | Ch9 절 04 |
| `ssh_tunnel.md` | 포트를 열지 않고 내 PC에서 서버 대시보드 보기 | Ch9 절 04 |

텔레그램 알림 코드는 `trading/notify.py`에 있다(Ch9 절 04).

## 코드가 아니라 '안내'를 받는 프롬프트

아래 프롬프트는 AI가 클릭 순서를 알려주는 것이라 저장소에 코드가 없다. 그날의 화면 기준으로 AI에게 그대로 물어보면 된다.

- "GCP에서 자동매매용 VM 인스턴스 만드는 방법 단계별로 알려줘. 서울 리전, Ubuntu 22.04, e2-micro 기준으로." (부록 D 97)
- "GCP Ubuntu 서버에서 /home/본인계정/trading/main.py를 systemd 서비스로 등록하는 방법 알려줘." (부록 D 101) → 결과물이 `trading.service`
- "GCP에서 월 예산 알림 설정하는 방법 알려줘. 예산의 80%, 100% 초과 시 이메일 알림 받게." (부록 D 99)

## 순서

1. 서버에 저장소를 통째로 올린다 (`git clone` 권장). 대시보드의 백테스트·리밸런싱·배당 화면이 `ch05_python_basics`, `ch07_strategies` 코드를 같이 쓰기 때문이다. 이때 경로는 `/home/본인계정/trading` 대신 `/home/본인계정/저장소이름/trading`이 되니 서비스 파일과 크론탭의 경로도 맞춰 바꾼다.
2. `bash ~/저장소이름/ch09_server/setup_venv.sh`. `trading` 폴더는 알아서 찾는다. 서버 시계도 한국 시간으로 맞춘다.
   - 시계만 따로 맞추려면 아래 세 줄을 친다. 서울 리전 서버도 처음에는 세계 표준시(UTC)라 9시간 느리다. 그대로 두면 8시 시작이 한국 시간 17시가 된다.

     ```
     sudo timedatectl set-timezone Asia/Seoul
     sudo systemctl restart cron
     date
     ```

   - `date`에 지금 한국 시각과 KST가 나오면 된다. 이미 돌고 있던 프로그램이 있으면 `sudo systemctl restart trading`처럼 다시 켠다.
3. `.env`를 만든다. `python get_token.py`로 연결 확인.
4. 서비스·타이머 파일을 `/etc/systemd/system/`에 복사하고 '본인계정'을 바꾼다.
5. `sudo systemctl enable --now trading-start.timer trading-stop.timer`
6. 대시보드: `dashboard.service`를 복사하고 `sudo systemctl enable --now dashboard`. `.env`에 `RUN_MODE=server`, `DASHBOARD_PASSWORD`를 넣는다.
7. 보는 법은 둘 중 하나:
   - SSH 터널(`ssh_tunnel.md`) — 포트를 안 연다. 가장 안전.
   - 밖에서 바로 — `dashboard.service`의 주소를 0.0.0.0으로 바꾸고, GCP 방화벽에서 8501을 **내 IP만** 허용, 비밀번호 필수.

> 대시보드의 '조건 지켜보기 시작' 버튼과 타이머·systemd가 따로 main.py를 켜면 두 개가 동시에 돈다. 나중에 켠 쪽은 `running.py`가 막지만, 어느 쪽이 도는지 헷갈린다.
> 그래서 서버 모드(`RUN_MODE=server`)에서는 버튼이 main.py를 직접 켜지 않고 `systemctl start trading`을 부른다.
