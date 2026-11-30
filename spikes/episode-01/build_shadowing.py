"""쉐도잉 트랙 만들기: 소리를 이어 붙이고, 가사 화면용 시간표(timeline.json)를 함께 만든다.

python build_shadowing.py small-talk 1          앱에 나가는 판(epNN/ 바로 아래). '따라:' 줄은 쓰지 않는다
python build_shadowing.py small-talk 1 --cut    자른 시험판(epNN/cut/ 아래). 앱과 R2에는 나가지 않는다

재발 방지(2026-11-30 성범 요청): 자른 판이 앱 폴더(epNN/ 바로 아래)에 놓여 있으면 build_page.py가 그것을 끌어와
upload_r2.py가 R2에 올려 버린다(11-26, 11-30 두 번 사고). 그래서 자른 판은 늘 cut/ 아래에만 만든다.
성범이 자른 판을 확인해 앱에 내기로 하면 CUT_LIVE를 True로 바꾸고 다시 만든다.

대본: content/stories/shadowing-<album>.md 의 '## N. 제목' 아래 'A: 영어 ★' / '뜻: 한국어' 줄.
목소리: audio/shadowing/<album>/epNN/clips/d1..dN.mp3 (대본 줄 순서), g1(Now, repeat after me.), g2(One more time.).
따라 하기 줄 정리(2026-11-11 성범 확인): 핵심 줄 뜻 아래 '따라: 영어 | 한국어 | 앞 0.62' 줄이 있으면 따라 하기에서는
그 글과 뜻을 보이고, 같은 소리 d{k}를 앞(쉼 뒤부터) 또는 뒤(그 자리까지)를 잘라 쓴다. '따라: 뺌'이면 따라 하기에서 뺀다.
정리안은 content/stories/shadowing-repeat-review.md.
흐름(2026-11-10 성범 결정): 시작음 → 대화 → Now, repeat after me. → 핵심 줄(★)마다 듣기, 멈춤, 듣기, 멈춤, 클릭음
(마지막 줄 뒤엔 클릭음 없음) → One more time. → 대화로 끝난다. 끝음은 없다.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
RAW = HERE / "audio" / "raw"
SR = 44100
# 앨범 폴더 이름 → 앱 파일 앞머리. 새 앨범은 뒤에 붙인다
CUT_LIVE = False  # True면 '따라:' 줄로 자른 판이 앱에 나가는 판이 된다. 성범 확인 전에는 False
TAG = {"small-talk": "s1", "daily-routine": "s2", "about-me": "s3", "social-skills": "s4", "eating-out": "s5", "speak-up": "s6", "swearing": "s7"}
GUIDE = {"g1": ("Now, repeat after me.", "이제 따라 말해 보세요."), "g2": ("One more time.", "한 번 더 들어 볼게요.")}


def script(album, n, cut=CUT_LIVE):
    text = (ROOT / "content" / "stories" / f"shadowing-{album}.md").read_text(encoding="utf-8")
    block = re.split(r"^## ", text, flags=re.M)
    block = next(b for b in block if re.match(rf"{n}\. ", b))
    title = re.match(r"\d+\. (.+)", block).group(1).strip()
    lines = []
    for raw in block.split("\n"):
        m = re.match(r"([AB]): (.+)", raw.strip())
        if m:
            en = m.group(2).strip()
            lines.append({"who": m.group(1), "text": en.replace("★", "").strip(), "key": "★" in en, "ko": None, "rep": None})
        m = re.match(r"뜻: (.+)", raw.strip())
        if m and lines:
            lines[-1]["ko"] = m.group(1).strip()
        m = re.match(r"따라: (.+)", raw.strip())
        if m and lines and cut:
            v = m.group(1).strip()
            if v == "뺌":
                lines[-1]["key"] = False
            else:
                en, ko, at = [x.strip() for x in v.split("|")]
                side, sec = at.split()
                lines[-1]["rep"] = {"text": en, "ko": ko, "side": side, "at": float(sec)}
    return title, lines


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))


def wav(src, af, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out)], check=True)


def silence(sec, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{sec:.3f}", "-c:a", "pcm_s16le", str(out)], check=True)


def build(album, n, cut=CUT_LIVE):
    d = HERE / "audio" / "shadowing" / album / f"ep{n:02d}"
    tmp = d / "tmp"; tmp.mkdir(exist_ok=True)
    title, lines = script(album, n, cut)
    wav(RAW / "sfx-start-shadowing.mp3", "volume=-4dB", tmp / "start.wav")
    wav(RAW / "sfx-next-soft.mp3", "atrim=0:1.0,afade=t=out:st=0.9:d=0.1,volume=-4dB", tmp / "click.wav")
    for k in range(1, len(lines) + 1):
        wav(d / "clips" / f"d{k}.mp3", "anull", tmp / f"d{k}.wav")
    for k, l in enumerate(lines, 1):
        r = l["rep"]
        if r and r["side"] == "앞":  # 쉼 뒤부터, 틱 소리 막는 페이드인과 짧은 앞 여백
            wav(d / "clips" / f"d{k}.mp3", f"atrim=start={r['at']},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,adelay=100:all=1", tmp / f"r{k}.wav")
        elif r:  # 그 자리까지, 짧은 페이드아웃
            wav(d / "clips" / f"d{k}.mp3", f"atrim=end={r['at']},afade=t=out:st={r['at'] - 0.05:.3f}:d=0.05", tmp / f"r{k}.wav")
    for g in GUIDE:
        wav(d / "clips" / f"{g}.mp3", "anull", tmp / f"{g}.wav")

    parts, tl, t = [], [], 0.0
    sil = {}

    def gap(sec):
        nonlocal t
        key = f"{sec:.2f}"
        if key not in sil:
            sil[key] = tmp / f"s_{key}.wav"; silence(sec, sil[key])
        parts.append(sil[key]); t += dur(sil[key])

    def put(f, line=None):
        nonlocal t
        L = dur(f); parts.append(f)
        if line:
            tl.append(line | {"start": round(t, 2), "end": round(t + L, 2)})
        t += L
        return L

    def say(k, section, kind="line"):
        l = lines[k - 1]
        speaker = "Me" if l["who"] == "A" else "Partner"
        r = l["rep"] if section == "repeat" else None
        if r:
            return put(tmp / f"r{k}.wav", {"speaker": speaker, "text": r["text"], "meaning": r["ko"], "section": section, "kind": kind})
        return put(tmp / f"d{k}.wav", {"speaker": speaker, "text": l["text"], "meaning": l["ko"], "section": section, "kind": kind})

    def dialogue(section):
        for k in range(1, len(lines) + 1):
            if k > 1: gap(0.4)
            say(k, section)

    def guide(g, section):
        en, ko = GUIDE[g]
        put(tmp / f"{g}.wav", {"speaker": "Guide", "text": en, "meaning": ko, "section": section, "kind": "guide"})

    put(tmp / "start.wav"); gap(0.5)
    dialogue("talk"); gap(1.0)
    guide("g1", "repeat"); gap(0.6)
    keys = [k for k, l in enumerate(lines, 1) if l["key"]]
    for j, k in enumerate(keys):
        L = say(k, "repeat")
        p = round(L * 1.2 + 0.5, 2)
        tl.append({"kind": "pause", "section": "repeat", "start": round(t, 2), "end": round(t + p, 2)}); gap(p)
        say(k, "repeat", "again")
        tl.append({"kind": "pause", "section": "repeat", "start": round(t, 2), "end": round(t + p, 2)}); gap(p)
        if j < len(keys) - 1:
            put(tmp / "click.wav"); gap(0.6)
    guide("g2", "replay"); gap(0.6)
    dialogue("replay")

    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    name = f"{TAG[album]}-{n:02d}"
    if cut and not CUT_LIVE:  # 시험판은 cut/ 아래에만 둔다
        d = d / "cut"; d.mkdir(exist_ok=True)
    mp3 = d / f"shadowing-{album}-{n:02d}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", str(mp3)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-c:a", "libopus", "-b:a", "24k", "-ac", "1", str(d / f"{name}.webm")], check=True)
    out = {"title": title, "duration": round(dur(mp3), 2),
           "sections": [{"key": "talk", "title": "Listen", "start": 0}, {"key": "repeat", "title": "Repeat", "start": 0}, {"key": "replay", "title": "Listen again", "start": 0}],
           "lines": tl}
    (d / "timeline.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(name, out["duration"], len(tl))


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]), CUT_LIVE or "--cut" in sys.argv)
