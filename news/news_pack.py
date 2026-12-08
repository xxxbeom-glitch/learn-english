"""뉴스 트랙을 R2의 내용 묶음에 합치는 공용 코드 (2026-12-08, 3단계).

두 곳에서 쓴다.
- news/publish_news.py: 클라우드 예약 작업. PC 폴더 없이, 지금 R2에 올라가 있는 내용 묶음을 받아 그날 뉴스 하나만 더해 다시 올린다.
- spikes/episode-01/data_pack.py: PC에서 묶음을 만들 때. 클라우드가 올린 뉴스는 PC 폴더에 없으니, 올라가 있는 뉴스를 받아 합친다.
  그러지 않으면 PC에서 다른 앨범을 고쳐 올릴 때 클라우드가 올린 뉴스가 사라진다.

뉴스 한 화 = scripts의 항목(course '뉴스 YYYY-MM') + 같은 자리의 eps(시간표) + 뉴스 월 앨범의 트랙.
화 번호 n은 그 달 안에서 날짜 차례(1부터). 들은 기록 이름표(course|n)라서 날짜 차례가 바뀌지 않게 항상 날짜로 정렬한다.
"""
import json
import re
import urllib.request

DATA_URL = "https://pub-54e325ce90af4f1bad3644fc22432096.r2.dev/data/"
AUDIO_BASE = "https://pub-54e325ce90af4f1bad3644fc22432096.r2.dev/audio/"
WEEK = "월화수목금토일"


def fetch(name):
    """R2 공개 주소에서 JSON 받기. 파이썬 기본 User-Agent는 403이 나서 바꾼다."""
    req = urllib.request.Request(DATA_URL + name, headers={"User-Agent": "Mozilla/5.0 side-a"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def live():
    """지금 올라가 있는 판: (manifest, content, albums)"""
    mf = fetch("manifest.json")
    return mf, fetch(mf["content"]), fetch(mf["albums"])


def day_key(title):
    """'12월 8일 화요일' → (12, 8)"""
    m, d = re.findall(r"\d+", title)[:2]
    return int(m), int(d)


def is_news(s):
    return s["course"].startswith("뉴스 ")


def news_items(content):
    """content에서 뉴스 화만: {(course, title): (script, ep)}"""
    return {(s["course"], s["title"]): (s, e) for s, e in zip(content["scripts"], content["eps"]) if is_news(s)}


def merge_content(content, items):
    """content의 뉴스 화를 items(위 모양)로 바꾼다. 뉴스가 아닌 화는 자리 그대로 두고, 뉴스는 맨 뒤에 달·날짜 차례로 붙인다."""
    keep = [(s, e) for s, e in zip(content["scripts"], content["eps"]) if not is_news(s)]
    news = sorted(items.values(), key=lambda se: (se[0]["course"], day_key(se[0]["title"])))
    count = {}
    for s, _ in news:
        count[s["course"]] = count.get(s["course"], 0) + 1
        s["n"] = count[s["course"]]
    pairs = keep + news
    content["scripts"] = [s for s, _ in pairs]
    content["eps"] = [e for _, e in pairs]
    return content


def merge_albums(albums, news_albums):
    """albums의 뉴스 월 앨범에 news_albums의 트랙을 합친다(트랙은 제목으로 합치고 날짜 차례). 새 달 앨범은 뉴스 앨범 맨 앞에."""
    by = {a["name"]: a for a in albums["albums"] if a["kind"] == "news"}
    for na in news_albums:
        a = by.get(na["name"])
        if a is None:
            a = {k: v for k, v in na.items() if k != "tracks"} | {"tracks": []}
            first = next((i for i, x in enumerate(albums["albums"]) if x["kind"] == "news"), len(albums["albums"]))
            albums["albums"].insert(first, a)
            by[a["name"]] = a
        t = {x["title"]: x for x in a["tracks"]}
        for x in na["tracks"]:
            t[x["title"]] = t.get(x["title"], {}) | x
        a["tracks"] = sorted(t.values(), key=lambda x: day_key(x["title"]))
    # 새 달이 앞에 오게 뉴스 앨범끼리 정렬(이름 '뉴스 YYYY-MM' 역순)
    idx = [i for i, x in enumerate(albums["albums"]) if x["kind"] == "news"]
    news = sorted((albums["albums"][i] for i in idx), key=lambda x: x["name"], reverse=True)
    for i, a in zip(idx, news):
        albums["albums"][i] = a
    return albums


def track_entry(stem, timeline, audio_sig):
    """make_app_track.py가 만든 시간표(n-YYYYMMDD.json) → (script, ep)"""
    course = f"뉴스 {stem[2:6]}-{stem[6:8]}"
    s = {"n": 0, "title": timeline["title"], "keys": [], "again": [], "notes": [], "sections": [], "kolines": [],
         "cast": ["해설"], "course": course}
    e = {k: v for k, v in timeline.items() if k != "title"} | {"file": f"{AUDIO_BASE}{stem}.webm?v={audio_sig}"}
    return s, e
