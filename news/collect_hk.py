"""한국경제 지면보기(네이버)에서 그날 기사 목록과 본문을 모은다.

python collect_hk.py [YYYYMMDD]  → news/data/YYYY-MM-DD/articles.json
- 목록: https://media.naver.com/press/015/newspaper?date=YYYYMMDD 의 면(A1, A2 ...)별 기사
- 본문: 각 기사 페이지의 #dic_area 글자만
요청은 기사마다 1초씩 쉬어 하루 한 번 수십 건만 보낸다.
"""
import html
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"})
    raw = urllib.request.urlopen(req, timeout=30).read()
    for enc in ("utf-8", "euc-kr"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", "ignore")


def clean(t):
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def listing(date):
    s = get(f"https://media.naver.com/press/015/newspaper?date={date}")
    out, seen = [], set()
    # 면 제목(<em>A1</em>면) 뒤로 다음 면 제목 전까지가 그 면의 기사
    parts = re.split(r'<span class="page_notation"><em>([A-Z]?\d+)</em>', s)
    for i in range(1, len(parts), 2):
        page, chunk = parts[i], parts[i + 1]
        for m in re.finditer(r'href="(https://n\.news\.naver\.com/article/newspaper/015/(\d+)\?date=\d+)"[\s\S]*?<strong>([\s\S]*?)</strong>', chunk):
            url, aid, title = m.group(1), m.group(2), clean(m.group(3))
            if aid in seen:
                continue
            seen.add(aid)
            out.append({"id": aid, "page": page, "title": title, "url": url})
    return out


def body(url):
    s = get(url)
    m = re.search(r'<article id="dic_area"[^>]*>([\s\S]*?)</article>', s)
    if not m:
        return ""
    t = m.group(1)
    t = re.sub(r'<em class="img_desc">[\s\S]*?</em>', "", t)  # 사진 설명은 뺀다
    return clean(t)


def main():
    kst = datetime.now(timezone(timedelta(hours=9)))
    date = sys.argv[1] if len(sys.argv) > 1 else kst.strftime("%Y%m%d")
    out = HERE / "data" / f"{date[:4]}-{date[4:6]}-{date[6:]}"
    out.mkdir(parents=True, exist_ok=True)
    arts = listing(date)
    print(f"{date} 기사 {len(arts)}개")
    for a in arts:
        try:
            a["body"] = body(a["url"])
        except Exception as e:  # 한 건 실패는 건너뛴다
            a["body"], a["error"] = "", str(e)[:200]
        time.sleep(1)
    (out / "articles.json").write_text(json.dumps(arts, ensure_ascii=False, indent=1), encoding="utf-8")
    print("저장:", out / "articles.json", "본문 없는 기사", sum(1 for a in arts if not a["body"]))


if __name__ == "__main__":
    main()
