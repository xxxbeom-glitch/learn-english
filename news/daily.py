"""아침 경제 뉴스 하루치를 클라우드 예약 작업에서 돌리는 순서 (2026-12-08, 3단계).

python news/daily.py check            오늘(KST) 뉴스가 R2에 이미 올라갔는지. 올라갔으면 'done', 아니면 'todo'
python news/daily.py collect          오늘 지면 기사 모으기 → news/data/<날짜>/articles.json. 지면이 없으면 'no-paper'를 찍고 끝(코드 3)
  (그다음 예약 작업의 Claude가 기사를 골라 news/data/<날짜>/script.md를 쓴다. 규칙은 docs/superpowers/specs/side-a-news.md 3번)
python news/daily.py build "부제"      음성(build_tts) → 앱 트랙(make_app_track) → R2 올리기(publish_news)
python news/daily.py push [--late]    오늘 뉴스가 R2에 있으면 푸시. --late(월요일 10:30): 06:00 뒤에 올라간 날만 보낸다(06:00에 이미 보냈으면 안 보냄)

지난 날짜로 돌리기: 환경 변수 SIDEA_NEWS_DATE=YYYY-MM-DD (2026-12-08 성범 요청, 지난 날 뉴스를 실전 시험으로 만들 때)
필요한 환경 변수: GOOGLE_TTS_API_KEY, CLOUDFLARE_API_TOKEN(R2 쓰기), SIDEA_FCM_KEY(FCM 서비스 계정 키 JSON 글자)
필요한 프로그램: python3, ffmpeg/ffprobe, node(npx wrangler), pip google-auth requests
"""
import datetime
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from news_pack import live  # noqa: E402

KST = datetime.timezone(datetime.timedelta(hours=9))
WEEK = "월화수목금토일"


def today():
    import os
    if os.environ.get("SIDEA_NEWS_DATE"):
        return datetime.date.fromisoformat(os.environ["SIDEA_NEWS_DATE"])
    return datetime.datetime.now(KST).date()


def published(d):
    """R2의 지금 판에서 그날 트랙을 찾는다. (있나, 올린 시각 'HH:MM' 또는 None)"""
    _, _, albums = live()
    title = f"{d.month}월 {d.day}일 {WEEK[d.weekday()]}요일"
    for a in albums["albums"]:
        if a["name"] == f"뉴스 {d:%Y-%m}":
            for t in a["tracks"]:
                if t["title"] == title:
                    return True, t.get("at")
    return False, None


def run(*cmd):
    print("$", " ".join(cmd), flush=True)
    subprocess.run([sys.executable, *cmd], check=True, cwd=HERE.parent)


def main():
    cmd, d = sys.argv[1], today()
    if cmd == "check":
        print("done" if published(d)[0] else "todo")
    elif cmd == "collect":
        run("news/collect_hk.py", f"{d:%Y%m%d}")
        arts = json.loads((HERE / "data" / f"{d:%Y-%m-%d}" / "articles.json").read_text(encoding="utf-8"))
        if not arts:
            print("no-paper")
            sys.exit(3)
        print(f"기사 {len(arts)}개")
    elif cmd == "build":
        sub = sys.argv[2]
        script = HERE / "data" / f"{d:%Y-%m-%d}" / "script.md"
        run("news/build_tts.py", str(script))
        run("news/make_app_track.py", f"{d:%Y-%m-%d}", sub)
        run("news/publish_news.py", f"{d:%Y-%m-%d}")
    elif cmd == "push":
        ok, at = published(d)
        if not ok:
            print("오늘 뉴스가 아직 없어요. 푸시 안 보냄")
            return
        if "--late" in sys.argv and (at or "00:00") < "06:00":
            print(f"06:00 전에 올라가({at}) 이미 보냈어요. 푸시 안 보냄")
            return
        run("news/send_push.py", "Morning Brief", f"{d.month}월 {d.day}일 아침 경제 해설이 올라왔어요")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
