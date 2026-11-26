import subprocess, re, sys, json, numpy as np, wave
from pathlib import Path

ROOT = Path(r"D:\project\learn-english\audio")
RAW = ROOT / "affirmation-main" / "raw"
MUSIC = ROOT / "affirmation-samples" / "music" / "ambient-meditation-aman-upputuri.mp3"
OUT_VOICE = RAW / "voice-joined.wav"
OUT = ROOT / "affirmation-main" / "affirmation-han-ambient.mp3"
SR = 44100
GAP = 4.0      # 문장 사이 넣는 무음(원래 쉼 약 0.6초 + 4초 = 약 4.6초)
EDGE = 0.3     # 묶음 첫/끝 문장 앞뒤에 남길 쉼
LEAD, TAIL = 1.0, 2.0   # 샘플과 같음
MUSIC_EARLY, MUSIC_END = 3.0, 4.0
OUT_TIMES = RAW / "times.json"
# 2026-11-26 성범 요청: 39번 "나는 전사의 심장과 용기를 갖고있어"를 뺀다(0부터 센 번호 38)
DROP = {38}
# 다시 만든 문장으로 바꿔 끼우기 {0부터 센 번호: wav 파일}. 앞뒤 쉼은 EDGE만 남긴 조각이어야 한다
REPLACE = {58: RAW / "fix59" / "take-1-cut.wav"}  # 59번 "해결해" 다시 만든 것(2026-11-26, 성범이 1번 고름)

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
    print(f"part-{i}: {dur:.2f}s head={head:.2f} tail={tail:.2f} inner={len(inner)} gaps={[round(e-s,2) for s,e in inner]}")
    if len(inner) != 14:
        sys.exit("문장 수가 15가 아님")
    cuts = [max(0, head - EDGE)] + [(s + e) / 2 for s, e in inner] + [min(dur, tail + EDGE)]
    starts = [head] + [e for s, e in inner]
    ends = [s for s, e in inner] + [tail]
    for a0, a1, s0, s1 in zip(cuts[:-1], cuts[1:], starts, ends):
        clips.append(a[int(a0 * SR):int(a1 * SR)])
        speech.append((s0 - a0, s1 - a0))

for k, f in REPLACE.items():
    a = decode(f)
    st, en = silences(f)
    s0 = en[0] if st and st[0] < 0.01 else 0.0
    s1 = st[-1] if st and (len(en) < len(st) or en[-1] > len(a) / SR - 0.01) else len(a) / SR
    clips[k], speech[k] = a, (s0, s1)
keep = [k for k in range(len(clips)) if k not in DROP]
clips, speech = [clips[k] for k in keep], [speech[k] for k in keep]
print("sentences:", len(clips))
sil = lambda t: np.zeros(int(t * SR), dtype=np.float32)
parts, times, t = [sil(LEAD)], [], LEAD
for k, c in enumerate(clips):
    if k:
        parts.append(sil(GAP)); t += GAP
    times.append((round(MUSIC_EARLY + t + speech[k][0] - 0.2, 2), round(MUSIC_EARLY + t + speech[k][1] + 0.2, 2)))
    parts.append(c); t += len(c) / SR
parts.append(sil(TAIL))
voice = np.concatenate(parts)
pcm = (np.clip(voice, -1, 1) * 32767).astype(np.int16)
with wave.open(str(OUT_VOICE), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
vlen = len(voice) / SR
total = MUSIC_EARLY + vlen + (MUSIC_END - TAIL) + 2.16  # 샘플: 26 = 3 + 18.84 + 4.16
json.dump({"duration": round(total, 2), "keep": keep, "lines": times}, open(OUT_TIMES, "w"))
print(f"voice {vlen:.2f}s total {total:.2f}s")

# 음악: 곡 자체가 앞 8초 서서히 커지고 끝 9초 서서히 작아져서, 8초 겹쳐 그대로 더하면 이음새가 평평함
OVER = 8.0
loops = int(np.ceil((total + OVER) / (60.0 - OVER))) + 1
inputs, chain = [], ""
for _ in range(loops):
    inputs += ["-i", str(MUSIC)]
prev = "[0:a]"
for j in range(1, loops):
    chain += f"{prev}[{j}:a]acrossfade=d={OVER}:c1=nofade:c2=nofade[m{j}];"
    prev = f"[m{j}]"
v = loops
chain += (f"{prev}atrim=0:{total:.3f},asetpts=N/SR/TB,volume=-13dB,afade=t=in:d={MUSIC_EARLY},"
          f"afade=t=out:st={total - MUSIC_END:.3f}:d={MUSIC_END}[mus];"
          f"[{v}:a]volume=4.8dB,aformat=channel_layouts=stereo,adelay={int(MUSIC_EARLY*1000)}:all=1,apad[voc];"
          f"[mus][voc]amix=inputs=2:normalize=0:duration=first[out]")
cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + ["-i", str(OUT_VOICE), "-filter_complex", chain,
       "-map", "[out]", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k", str(OUT)]
subprocess.run(cmd, check=True)
print("done", OUT)
