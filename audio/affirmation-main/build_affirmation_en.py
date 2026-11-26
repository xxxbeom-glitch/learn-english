# 자기확언 EP2(영어, Gabriel) 만들기. 한국어 편 build_affirmation.py와 같은 값.
# 영어는 쉼 길이로 문장 경계가 다 갈리지 않아서, 문장 안의 쉼(DROP)을 손으로 골라 뺐다(2026-11-26 구간 길이로 확인).
import subprocess, re, sys, json, numpy as np, wave
from pathlib import Path

ROOT = Path(r"D:\project\learn-english\audio")
RAW = ROOT / "affirmation-main" / "raw-en"
MUSIC = ROOT / "affirmation-samples" / "music" / "ambient-meditation-aman-upputuri.mp3"
OUT_VOICE = RAW / "voice-joined.wav"
OUT = ROOT / "affirmation-main" / "affirmation-gabriel-ambient.mp3"
OUT_TIMES = RAW / "times.json"
SR = 44100
GAP, EDGE, LEAD, TAIL = 4.0, 0.3, 1.0, 2.0
MUSIC_EARLY, MUSIC_END = 3.0, 4.0
# 묶음별로 문장 안에 있는 쉼의 번호(0부터): 16번 "secure, and", 37번 "different. Tough", 38번 "winning, my way"
DROP = {1: [], 2: [0], 3: [6, 8], 4: []}

def decode(p):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, dtype=np.float32)

def silences(p):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "silencedetect=n=-40dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return st, en

clips, speech = [], []   # speech: 잘린 조각 안에서 말이 시작하고 끝나는 시각
for i in range(1, 5):
    p = RAW / f"part-{i}.mp3"
    a = decode(p)
    dur = len(a) / SR
    st, en = silences(p)
    if len(en) < len(st):
        en.append(dur)
    gaps = list(zip(st, en))
    head = gaps[0][1] if gaps and gaps[0][0] < 0.01 else 0.0
    tail = gaps[-1][0] if gaps and gaps[-1][1] > dur - 0.01 else dur
    inner = [(s, e) for s, e in gaps if s > 0.01 and e < dur - 0.01]
    inner = [g for k, g in enumerate(inner) if k not in DROP[i]]
    if len(inner) != 14:
        sys.exit(f"part-{i}: 문장 수가 15가 아님 ({len(inner) + 1})")
    cuts = [max(0, head - EDGE)] + [(s + e) / 2 for s, e in inner] + [min(dur, tail + EDGE)]
    starts = [head] + [e for s, e in inner]
    ends = [s for s, e in inner] + [tail]
    for a0, a1, s0, s1 in zip(cuts[:-1], cuts[1:], starts, ends):
        clips.append(a[int(a0 * SR):int(a1 * SR)])
        speech.append((s0 - a0, s1 - a0))

sil = lambda t: np.zeros(int(t * SR), dtype=np.float32)
parts, times, t = [sil(LEAD)], [], LEAD
for k, c in enumerate(clips):
    if k:
        parts.append(sil(GAP)); t += GAP
    times.append((round(MUSIC_EARLY + t + speech[k][0] - 0.2, 2), round(MUSIC_EARLY + t + speech[k][1], 2)))
    parts.append(c); t += len(c) / SR
parts.append(sil(TAIL))
voice = np.concatenate(parts)
with wave.open(str(OUT_VOICE), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())
vlen = len(voice) / SR
total = MUSIC_EARLY + vlen + (MUSIC_END - TAIL) + 2.16
json.dump({"duration": round(total, 2), "lines": times}, open(OUT_TIMES, "w"))
print(f"sentences {len(clips)} voice {vlen:.2f}s total {total:.2f}s")

OVER = 8.0
loops = int(np.ceil((total + OVER) / (60.0 - OVER))) + 1
inputs, chain, prev = [], "", "[0:a]"
for _ in range(loops):
    inputs += ["-i", str(MUSIC)]
for j in range(1, loops):
    chain += f"{prev}[{j}:a]acrossfade=d={OVER}:c1=nofade:c2=nofade[m{j}];"
    prev = f"[m{j}]"
chain += (f"{prev}atrim=0:{total:.3f},asetpts=N/SR/TB,volume=-13dB,afade=t=in:d={MUSIC_EARLY},"
          f"afade=t=out:st={total - MUSIC_END:.3f}:d={MUSIC_END}[mus];"
          f"[{loops}:a]volume=4.8dB,aformat=channel_layouts=stereo,adelay={int(MUSIC_EARLY*1000)}:all=1,apad[voc];"
          f"[mus][voc]amix=inputs=2:normalize=0:duration=first[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-i", str(OUT_VOICE), "-filter_complex", chain,
                "-map", "[out]", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k", str(OUT)], check=True)
print("done", OUT)
