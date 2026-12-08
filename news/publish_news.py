"""그날 뉴스 트랙 하나만 R2에 올린다. PC 폴더 없이 돈다 (2026-12-08, 3단계 클라우드 예약 작업용).

python news/publish_news.py 2026-12-08 [--dry] [--tag A]
- --tag A: make_app_track.py --tag 로 만든 시험안 트랙(n-YYYYMMDD-a)을 올린다
- 먼저 make_app_track.py가 만든 것: spikes/episode-01/audio/news/n-YYYYMMDD.json(시간표), spikes/episode-01/app/n-YYYYMMDD.webm(소리), news-albums.json
- 지금 R2에 올라가 있는 판(manifest, content, albums)을 받아 뉴스 화 하나만 더하거나 바꾸고, 다른 앨범은 손대지 않는다.
- 올리는 것은 딱 넷: audio/n-YYYYMMDD.webm, data/content-지문.json, data/albums-지문.json, data/manifest.json(맨 마지막)
  (AGENTS.md 7번: 올릴 목록을 먼저 찍고, 이 넷 말고 다른 것이 끼면 멈춘다)
- --dry: 올리지 않고 news/data/<날짜>/publish/에 만들 파일만 쓴다.
- 올리기는 wrangler. 클라우드에서는 환경 변수 CLOUDFLARE_API_TOKEN(R2 쓰기 권한)이 있어야 한다.
PC에서 다른 앨범을 올릴 때는 data_pack.py가 R2의 뉴스를 받아 합치므로 여기서 올린 뉴스가 지워지지 않는다.
"""
import datetime
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from news_pack import live, merge_albums, merge_content, news_items, track_entry

HERE = Path(__file__).parent
APP = HERE.parent / "spikes" / "episode-01"
BUCKET = "side-a-audio"
ACCOUNT = "4dca8890d93f9b7b8aeb2d04125427ff"  # upload_r2.py와 같은 계정
KST = datetime.timezone(datetime.timedelta(hours=9))
_W = os.environ.get("SIDEA_WRANGLER")
WRANGLER = ["node", _W] if _W else ["npx", "-y", "wrangler@latest"]


def sig(b):
    return hashlib.sha1(b).hexdigest()[:8]


def put(key, path, ctype, cache):
    r = subprocess.run([*WRANGLER, "r2", "object", "put", f"{BUCKET}/{key}", "--file", str(path), "--remote",
                        "--content-type", ctype, "--cache-control", cache],
                       env=os.environ | {"CLOUDFLARE_ACCOUNT_ID": ACCOUNT}, capture_output=True, text=True, encoding="utf-8",
                       shell=not _W and sys.platform == "win32")
    if r.returncode:
        sys.exit(f"올리기 실패: {key} {(r.stderr or r.stdout)[-500:]}")
    print("올림", key, flush=True)


def main():
    day = sys.argv[1]
    dry = "--dry" in sys.argv
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else None
    d = datetime.date.fromisoformat(day)
    stem = f"n-{d:%Y%m%d}" + (f"-{tag.lower()}" if tag else "")
    tl = json.loads((APP / "audio" / "news" / f"{stem}.json").read_text(encoding="utf-8"))
    webm = APP / "app" / f"{stem}.webm"
    audio = webm.read_bytes()
    news_albums = json.loads((APP / "news-albums.json").read_text(encoding="utf-8"))

    mf, content, albums = live()
    items = news_items(content)
    s, e = track_entry(stem, tl, sig(audio))
    before = len(content["scripts"])
    items[(s["course"], s["title"])] = (s, e)
    merge_content(content, items)
    at = datetime.datetime.now(KST).strftime("%H:%M")  # 올린 시각. daily.py push --late(월요일 10:30)가 06:00에 이미 보냈는지 가린다
    merge_albums(albums, [a | {"tracks": [t | {"at": at} for t in a["tracks"] if t["title"] == tl["title"]]}
                          for a in news_albums if a["name"] == s["course"]])
    if not any(t["title"] == tl["title"] for a in albums["albums"] if a["name"] == s["course"] for t in a["tracks"]):
        sys.exit(f"news-albums.json에 '{tl['title']}' 트랙이 없어요. make_app_track.py를 먼저 돌리세요")

    cb = json.dumps(content, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ab = json.dumps(albums, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    new = dict(mf)
    new["content"], new["albums"] = f"content-{sig(cb)}.json", f"albums-{sig(ab)}.json"
    new["v"] = max(int(datetime.datetime.now(KST).strftime("%Y%m%d%H%M")), mf["v"] + 1)

    out = HERE / "data" / day / (f"style-{tag}" if tag else "") / "publish"
    out.mkdir(parents=True, exist_ok=True)
    files = {new["content"]: cb, new["albums"]: ab, "manifest.json": json.dumps(new, ensure_ascii=False).encode("utf-8")}
    for name, b in files.items():
        (out / name).write_bytes(b)

    todo = [f"audio/{stem}.webm"] + [f"data/{n}" for n in files]
    print(f"지금 판 {mf['v']} → 새 판 {new['v']}. 화 {before} → {len(content['scripts'])}")
    print("올릴 목록:", *todo, sep="\n  ")
    allowed = {f"audio/{stem}.webm", f"data/{new['content']}", f"data/{new['albums']}", "data/manifest.json"}
    if set(todo) != allowed or len(todo) != 4:
        sys.exit("올릴 목록에 다른 것이 끼었어요. 멈춰요")
    if dry:
        print("--dry: 올리지 않았어요.", out)
        return
    put(f"audio/{stem}.webm", webm, "audio/webm", "public, max-age=86400")
    for name in (new["content"], new["albums"]):
        put(f"data/{name}", out / name, "application/json", "public, max-age=31536000, immutable")
    put("data/manifest.json", out / "manifest.json", "application/json", "no-store")  # 맨 마지막
    print("올렸어요. 판", new["v"])


if __name__ == "__main__":
    main()
