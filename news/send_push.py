"""Side A 폰 앱에 푸시 알림을 보낸다 (Firebase fuckmyprojects의 FCM, 주제 'sidea-news').

python news/send_push.py "제목" "본문"
- 앱은 켤 때 주제 'sidea-news'를 구독한다(template.html의 PUSH). 그래서 폰 토큰 없이 주제로 보낸다.
- 알림을 누르면 앱이 열려 새 판을 받고 최근 뉴스 앨범을 연다.
- 인증: 환경 변수 GOOGLE_APPLICATION_CREDENTIALS(서비스 계정 키 파일)가 있으면 그것으로, 없으면 PC의 gcloud 로그인(psblove88) 토큰으로.
  PC 시험은 gcloud로 했다(2026-12-08). 클라우드 예약 작업(3단계)에는 서비스 계정 키가 필요하다.
- FCM 보내기는 무료다(요금 없음).
"""
import json
import os
import subprocess
import sys
import urllib.request

PROJECT = "fuckmyprojects"
TOPIC = "sidea-news"


def token():
    # 클라우드 예약 작업: 환경 변수 SIDEA_FCM_KEY에 키 파일 내용(JSON 글자) 그대로. PC: GOOGLE_APPLICATION_CREDENTIALS에 키 파일 경로
    # 키는 서비스 계정 sidea-news-push(FCM 보내기 권한만, 2026-12-08 성범 동의로 만듦). PC 사본은 signing/sidea-news-push.json
    text, path = os.environ.get("SIDEA_FCM_KEY"), os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if text or path:
        from google.oauth2 import service_account  # pip install google-auth requests
        from google.auth.transport.requests import Request
        info = json.loads(text) if text else json.loads(open(path, encoding="utf-8").read())
        c = service_account.Credentials.from_service_account_info(info, scopes=["https://www.googleapis.com/auth/firebase.messaging"])
        c.refresh(Request())
        return c.token
    r = subprocess.run("gcloud auth print-access-token", shell=True, capture_output=True, text=True)
    if r.returncode:
        sys.exit("gcloud 토큰을 못 받았어요: " + r.stderr[-300:])
    return r.stdout.strip()


def send(title, body):
    msg = {"message": {"topic": TOPIC,
                       "notification": {"title": title, "body": body},
                       "android": {"priority": "high", "notification": {"channel_id": "news", "icon": "ic_stat_news"}}}}
    req = urllib.request.Request(f"https://fcm.googleapis.com/v1/projects/{PROJECT}/messages:send", data=json.dumps(msg).encode(),
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json",
                                          "x-goog-user-project": PROJECT})
    try:
        print(json.load(urllib.request.urlopen(req, timeout=30)))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:500]}")


if __name__ == "__main__":
    send(sys.argv[1], sys.argv[2])
