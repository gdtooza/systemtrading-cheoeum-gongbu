# 포트를 열지 않고 서버 대시보드 보기 — SSH 터널

가장 안전한 방법이다. 방화벽에 8501을 열지 않는다. 내 PC에서 서버로 '비밀 통로'를 하나 뚫고 그 통로로만 본다.

내 PC 터미널에서 (gcloud CLI가 깔려 있을 때):

```
gcloud compute ssh 내서버이름 --zone asia-northeast3-a -- -L 8501:localhost:8501
```

일반 ssh라면:

```
ssh -i 내개인키 -L 8501:localhost:8501 본인계정@서버IP
```

창을 켜 둔 채로 브라우저에서 http://localhost:8501 을 연다. 창을 닫으면 통로도 닫힌다.

- 스마트폰으로 보고 싶으면 이 방법은 불편하다. 그때는 방화벽에서 '내 IP만 허용' + 비밀번호(DASHBOARD_PASSWORD) 조합을 쓴다. (본문 Chapter 9 절 04)
- 막히면 AI에게: "GCP 서버의 8501 포트를 SSH 터널로 내 PC에서 여는 명령어 알려줘. 윈도우야."
