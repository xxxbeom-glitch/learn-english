# 어떻게 살아야 하나 트랙을 앱용으로: 시간표(r6-NN.json)와 소리(r6-NN.webm)를 만든다
# 사용: python make_app_track.py 번호 영어제목 장이름 트랙.mp3 raw/조각들...
#   예) python make_app_track.py 1 "Prologue" "프롤로그" htl-00-prologue.mp3 raw/prologue-1.mp3 ...
# 가사 줄은 문장 하나씩(2026-11-30 성범: 문단 단위라 한 번에 너무 많이 켜짐).
# 줄 시간: 조각 안의 쉼(조용한 곳)들 가운데 문장 수만큼을 골라 문장 경계로 쓴다. 글자 수로 짐작한 자리에 가깝고
# 쉼이 길수록 잘 고른다(문장 끝 쉼이 쉼표 쉼보다 길다). 고른 쉼이 끝나는 때가 다음 문장 시작이다.
# 가사 글자는 읽기용으로 고친다: 대본은 음성용이라 숫자를 한글로 썼다(십육 세기). DISPLAY 표로 16세기처럼 바꾼다.
# 트랙 짜임은 build_track.py와 같아야 한다: 책장 소리 1.2초 + 쉼 1초, 조각 사이 1.8초.
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
APP = HERE.parent.parent / "spikes" / "episode-01"
LEAD, GAP = 2.2, 1.8
# 음성용 글 → 가사용 글. 뒤 장을 만들 때 대본에서 한글 숫자를 찾아 더한다
DISPLAY = {"십육 세기": "16세기", "십구 세기": "19세기", "십이장": "12장", "이십이 절": "22절", "오십일 장": "51장",
           "십일장 사절": "11장 4절", "이십 분": "20분", "오천백스물일곱 개": "5,127개", "십 분": "10분", "삼십 초": "30초",
           "천구백구십팔년": "1998년", "제이 케이 롤링": "J. K. 롤링"}


def show(t):
    for a, b in DISPLAY.items():
        t = t.replace(a, b)
    return t


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def silences(f):
    err = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-38dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return [(a, b) for a, b in zip(s, e) if a > 0.1]


def sentences(text):
    out = []
    for row in text.split("\n"):
        out += [x.strip() for x in re.split(r"(?<=[.?!])\s+", row.strip()) if x.strip()]
    return out


def pick(sil, exp):
    """문장 경계 len(exp)개를 쉼에서 차례대로 고른다(동적 계획법). 쉼이 모자라면 짐작 자리를 그대로 쓴다."""
    n, m = len(exp), len(sil)
    if n == 0:
        return []
    if m < n:
        return [(e, e) for e in exp]
    cost = lambda k, j: ((sum(sil[j]) / 2 - exp[k]) / 1.5) ** 2 - 3.0 * min(sil[j][1] - sil[j][0], 1.0)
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
                best[k][j] = run + cost(k, j); back[k][j] = arg
    j = min(range(m), key=lambda j: best[n - 1][j])
    seq = []
    for k in range(n - 1, -1, -1):
        seq.append(j); j = back[k][j]
    return [sil[j] for j in reversed(seq)]


if __name__ == "__main__":
    n, title, chapter, track, parts = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
    texts = json.loads((HERE / "raw" / (Path(parts[0]).stem.rsplit("-", 1)[0] + "-parts.json")).read_text(encoding="utf-8"))
    lines, secs, t0 = [], [], LEAD
    for i, (f, text) in enumerate(zip(parts, texts)):
        key = "talk"
        if isinstance(text, dict):
            key = f"s{i}"
            secs.append({"key": key, "title": show(text["title"].lstrip("# ").strip()), "start": round(t0 if i else 0, 2)})
            text = text["text"]
        d, sil = dur(f), silences(f)
        rows = sentences(text)
        total, acc, exp = sum(len(r) for r in rows), 0, []
        for r in rows[:-1]:
            acc += len(r); exp.append(d * acc / total)
        cuts = pick(sil, exp)
        starts = [0.0] + [b for a, b in cuts]
        ends = [a for a, b in cuts] + [d]
        for k, r in enumerate(rows):
            lines.append({"speaker": "", "text": show(r), "section": key, "kind": "line",
                          "start": round(t0 + max(starts[k] - 0.05, 0), 2), "end": round(t0 + ends[k], 2)})
        t0 += d + GAP
    total = dur(track)
    out = {"title": title, "duration": round(total, 2), "sections": secs or [{"key": "talk", "title": chapter, "start": 0}], "lines": lines}
    (APP / "audio" / "podcast" / f"r6-{n:02d}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", track, "-ac", "1", "-c:a", "libopus", "-b:a", "32k",
                    str(APP / "app" / f"r6-{n:02d}.webm")], check=True)
    print(f"r6-{n:02d}", title, len(lines), "줄", round(total, 1), "초")
