"""그날 뉴스 해설을 Side A 앱 트랙으로: 시간표(가사)와 소리(webm)를 만들고 news-albums.json의 월 앨범에 넣는다.

python news/make_app_track.py 2026-12-08 ["부제"] [--tag A]
- --tag A: 같은 날 대본 시험안(2026-12-08 성범 요청, 짧은 스타일 비교). news/data/<날짜>/style-A/ 를 읽고 트랙 이름 'n-YYYYMMDD-a', 제목 끝에 ' A안'
- 읽는 것: news/data/<날짜>/script.md, news-Kore.mp3 (build_tts.py 결과)
- 만드는 것: spikes/episode-01/audio/news/n-YYYYMMDD.json (시간표), spikes/episode-01/app/n-YYYYMMDD.webm (Opus 24kbps 모노)
- spikes/episode-01/news-albums.json: kind 'news' 월 앨범(name '뉴스 YYYY-MM')이 없으면 만들고(새 달이 앞), 트랙을 날짜 차례로 넣는다. 앱은 최신을 위에 보인다.
- 가사 줄은 문장 하나씩. 줄 시간은 소리의 쉼에서 고른다: 먼저 문단 경계(긴 쉼), 그다음 문단 안 문장 경계(timing).
- 소제목('## ')은 읽으므로 가사에도 한 줄로 넣고, 기사마다 가사 묶음(section)을 나눠 사이를 띄운다. '여는 말', '마무리'는 안 읽으니 줄도 없다.
이 뒤 순서: spikes/episode-01 에서 build_page.py → (올릴 목록 확인) upload_r2.py → build_pwa.py → publish_data.py
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
APP = ROOT / "spikes" / "episode-01"
WEEK = "월화수목금토일"


# 아래 둘은 audio/philo26-main/make_app_track.py와 같다. 그 폴더는 git에 없어 클라우드 예약 작업에서 못 읽으므로 옮겨 왔다(2026-12-08)
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def silences(f):
    err = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-38dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return [(a, b) for a, b in zip(s, e) if a > 0.1]


def show(t):
    """가사에 보일 글자: 'ETF{이티에프}'의 중괄호 읽기를 뺀다(읽기는 build_tts.speak가 쓴다)"""
    return re.sub(r"\{[^{}]+\}", "", t)


def parse(md):
    """대본 → [[묶음 제목, 소제목 줄 또는 None, [[문단의 문장...], ...]], ...]. 소제목도 한 문단으로 친다."""
    blocks, cur = [], None
    for b in md.split("\n\n"):
        b = b.strip()
        if not b or b.startswith("# ") or b.startswith("출처") or b.startswith("고른 기사"):
            continue
        if b.startswith("## "):
            h = b[3:].strip()
            cur = [h, None if h in ("여는 말", "마무리") else h, []]
            if cur[1]:
                cur[2].append([h])
            blocks.append(cur)
            continue
        if cur is None:
            cur = ["여는 말", None, []]
            blocks.append(cur)
        cur[2].append([x.strip() for x in re.split(r"(?<=[.?!])\s+", b.replace("\n", " ")) if x.strip()])
    return blocks


def expect(lens, a, b):
    """글자 수 비례로 a~b 사이에 놓을 경계 자리(len(lens)-1개)"""
    sc, out, acc = (b - a) / max(sum(lens), 1), [], 0
    for x in lens[:-1]:
        acc += x
        out.append(a + acc * sc)
    return out


def align(sil, exp, tol, lw):
    """경계 len(exp)개를 쉼에서 차례대로 고른다(동적 계획법). 쉼이 모자라면 짐작 자리를 그대로 쓴다.
    tol: 짐작 자리에서 벗어나도 되는 정도(초), lw: 긴 쉼을 얼마나 좋아할지"""
    n, m = len(exp), len(sil)
    if n == 0:
        return []
    if m < n:
        return [(e, e) for e in exp]
    cost = lambda k, j: ((sum(sil[j]) / 2 - exp[k]) / tol) ** 2 - lw * min(sil[j][1] - sil[j][0], 1.5)
    INF = float("inf")
    best = [[INF] * m for _ in range(n)]
    back = [[-1] * m for _ in range(n)]
    for j in range(m):
        best[0][j] = cost(0, j)
    for k in range(1, n):
        run, arg = INF, -1
        for j in range(m):
            if j >= 1 and best[k - 1][j - 1] < run:
                run, arg = best[k - 1][j - 1], j - 1
            if arg >= 0:
                best[k][j] = run + cost(k, j)
                back[k][j] = arg
    j = min(range(m), key=lambda j: best[n - 1][j])
    seq = []
    for k in range(n - 1, -1, -1):
        seq.append(j)
        j = back[k][j]
    return [sil[j] for j in reversed(seq)]


def timing(paras, spans, sil):
    """줄 시간. 문단(또는 소제목)마다 시작과 끝은 build_tts.py가 남긴 news-Kore-units.json에서 정확히 안다.
    문단 안의 문장 경계만 소리의 쉼에서 글자 수로 짐작한 자리에 가까운 것을 고른다(문단마다 새로 맞추니 밀림이 쌓이지 않는다).    paras: [[문장...], ...], spans: [(시작, 끝), ...] → 문장마다 (시작, 끝)"""
    out = []
    for p, (a, b) in zip(paras, spans):
        inner = [x for x in sil if x[0] > a + 0.3 and x[1] < b - 0.1]
        sc = align(inner, expect([len(t) for t in p], a, b), 1.5, 3)
        out += list(zip([a] + [y for _, y in sc], [x for x, _ in sc] + [b]))
    return out


def main():
    argv = sys.argv[1:]
    tag = None
    if "--tag" in argv:
        i = argv.index("--tag")
        tag = argv[i + 1]
        del argv[i:i + 2]
    day = argv[0]
    d = datetime.date.fromisoformat(day)
    src = HERE / "data" / day / (f"style-{tag}" if tag else "")
    mp3 = src / "news-Kore.mp3"
    blocks = parse(show((src / "script.md").read_text(encoding="utf-8")))
    paras, keys = [], []  # 문단들, 문장마다 묶음 번호
    for k, (_, _, ps) in enumerate(blocks):
        for p in ps:
            paras.append(p)
            keys += [k] * len(p)
    total = dur(str(mp3))
    sil = silences(str(mp3))
    spans = [u["t"] for u in json.loads((src / "news-Kore-units.json").read_text(encoding="utf-8")) if u["t"]]
    if len(spans) != len(paras):
        sys.exit(f"문단 수가 달라요: 대본 {len(paras)}, 음성 {len(spans)}. build_tts.py를 다시 돌리세요")
    times = timing(paras, spans, sil)
    texts = [t for p in paras for t in p]
    lines, secs = [], []
    for k, t, (a, b) in zip(keys, texts, times):
        key = f"s{k}"
        if not secs or secs[-1]["key"] != key:
            secs.append({"key": key, "title": blocks[k][0], "start": round(a, 2)})
        lines.append({"speaker": "", "text": t, "section": key, "kind": "line", "start": round(a, 2), "end": round(b, 2)})
    stem = f"n-{d:%Y%m%d}" + (f"-{tag.lower()}" if tag else "")
    title = f"{d.month}월 {d.day}일 {WEEK[d.weekday()]}요일" + (f" {tag}안" if tag else "")
    (APP / "audio" / "news").mkdir(parents=True, exist_ok=True)
    (APP / "audio" / "news" / f"{stem}.json").write_text(
        json.dumps({"title": title, "duration": round(total, 2), "sections": secs, "lines": lines}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ac", "1", "-c:a", "libopus", "-b:a", "24k",
                    str(APP / "app" / f"{stem}.webm")], check=True)
    # 뉴스 월 앨범은 albums.json이 아니라 news-albums.json에 둔다(data_pack.albums_line이 합친다). 매일 바뀌는 파일을 따로 둬서 사람이 고치는 albums.json과 섞이지 않게
    path = APP / "news-albums.json"
    albums = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    name = f"뉴스 {d:%Y-%m}"
    al = next((a for a in albums if a["name"] == name), None)
    if al is None:
        al = {"kind": "news", "name": name, "en": f"{d.year}년 {d.month}월", "mark": f"{d.month}월",
              "about": "한국경제 아침 해설", "color": "#14202e", "tracks": []}
        albums.insert(0, al)  # 새 달이 앞(홈 선반에서 왼쪽)
    track = {"title": title}
    if len(argv) > 1:
        track["ko"] = argv[1]
    al["tracks"] = [t for t in al["tracks"] if t["title"] != title] + [track]
    al["tracks"].sort(key=lambda t: tuple(int(x) for x in re.findall(r"\d+", t["title"])[:2]))
    path.write_text(json.dumps(albums, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{stem}: {len(lines)}줄, 묶음 {len(secs)}개, {total:.1f}초 → 앨범 '{al['en']}' {len(al['tracks'])}트랙")


if __name__ == "__main__":
    main()
