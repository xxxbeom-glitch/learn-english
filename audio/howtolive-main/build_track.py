# 어떻게 살아야 하나 트랙 잇기: 책장 효과음 + 쉼 + 덩어리들(사이 1.8초) + 끝 2초, 목소리는 loudnorm -18 LUFS
# 사용: python build_track.py 출력.mp3 raw/조각1.mp3 raw/조각2.mp3 ...
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
SFX = HERE.parent / "downloads" / "FOLYProp-fast_turning_of_book-Elevenlabs.mp3"
out, parts = sys.argv[1], sys.argv[2:]
voice = HERE / "raw" / ("_voice-" + Path(out).stem + ".wav")
n = len(parts)
f = "".join(f"[{i}]apad=pad_dur={2 if i == n-1 else 1.8}[p{i}];" for i in range(n))
f += "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,aformat=sample_rates=44100:channel_layouts=mono,loudnorm=I=-18:TP=-1.5:LRA=11[v]"
cmd = ["ffmpeg", "-v", "error", "-y"]
for p in parts: cmd += ["-i", p]
subprocess.run(cmd + ["-filter_complex", f, "-map", "[v]", "-ar", "44100", str(voice)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SFX), "-i", str(voice), "-filter_complex",
    "[0]atrim=0:1.2,volume=-2dB,afade=t=out:st=1.0:d=0.2,aformat=sample_rates=44100:channel_layouts=mono,apad=pad_dur=1.0[s];"
    "[1]aformat=sample_rates=44100:channel_layouts=mono[v];[s][v]concat=n=2:v=0:a=1", "-b:a", "192k", out], check=True)
voice.unlink()
print(out, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip())
