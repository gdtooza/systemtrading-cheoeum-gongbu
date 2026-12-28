#!/usr/bin/env bash
# Chapter 9 절 01 — 서버에 파이썬 환경 만들기 (Ubuntu)
# 부록 D 98번: "GCP Ubuntu 22.04 서버에서 내 깃허브 저장소를 git clone 하고, 그 폴더 안에 가상환경(venv)을 만들어 requirements.txt로
#              라이브러리를 설치하는 명령어 알려줘. 파이썬은 서버에 기본으로 있는 걸 써."
# 사용: 저장소를 통째로 받았으면   bash ~/저장소이름/ch09_server/setup_venv.sh
#       trading 폴더만 올렸으면    이 파일도 올리고 bash setup_venv.sh   (trading은 /home/본인계정/trading)
set -e

# trading 폴더 찾기: 이 파일 옆의 저장소 폴더를 먼저 보고, 없으면 ~/trading
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$HERE/../trading/main.py" ]; then
    TRADING="$(cd "$HERE/../trading" && pwd)"
elif [ -f "$HOME/trading/main.py" ]; then
    TRADING="$HOME/trading"
else
    echo "trading 폴더를 찾지 못했다. 저장소를 통째로 받거나, trading 폴더를 $HOME/trading 에 올린 뒤 다시 실행하자."
    exit 1
fi
echo "설치할 폴더: $TRADING"

# 서버 시계를 한국 시간으로. 서울 리전도 처음에는 세계 표준시(UTC)라 9시간 느리다
sudo timedatectl set-timezone Asia/Seoul
sudo systemctl restart cron || true    # 크론탭은 다시 켜야 바뀐 시간을 쓴다
date

sudo apt update
sudo apt install -y python3 python3-venv python3-pip
cd "$TRADING"
python3 -m venv .venv                 # 가상환경 만들기
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python --version
echo "끝. .env 파일을 만들고(.env.example 참고) python get_token.py 로 연결을 확인하자."
echo "서비스 파일과 크론탭에 적을 폴더: $TRADING"
