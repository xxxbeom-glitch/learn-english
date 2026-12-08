"""해설 대본(script.md)을 구글 Cloud TTS(Chirp 3 HD)로 읽혀 mp3 한 개로 만든다.

python build_tts.py news/data/2026-12-08/script.md [목소리]        → 같은 폴더 news-<목소리>.mp3
python build_tts.py --sample 목소리1 목소리2 ...                   → news/samples/<목소리>.mp3 (같은 문장)
- 키: learn-english/.env 의 GOOGLE_TTS_API_KEY (xxx.beom 체험판 프로젝트, Chirp 3 HD 월 100만 자 무료). 화면에 찍지 않는다.
- '# ' 제목 줄과 그 아래 '출처', '고른 기사' 줄은 읽지 않는다. '## ' 소제목은 읽고, 앞뒤로 긴 쉼을 둔다.
- 문단(또는 소제목) 하나씩 요청해 wav로 받고, 쉼을 넣어 이어 붙인다. 문단마다 시작과 끝 시각을 news-<목소리>-units.json에 남긴다(앱 가사용, 2026-12-08).
- 쓴 글자 수를 마지막에 알려 준다.
- 읽는 말(2026-12-08 성범 요청): 대본은 앱 가사에 그대로 보이므로 ETF, PER, %처럼 신문에 쓰는 대로 쓰고, 음성으로 보낼 때만 speak()가
  news/tts_read.json 표와 대본 속 ETF{이티에프} 같은 중괄호 읽기로 바꾼다. 바꾼 뒤에도 영어 약자가 남으면 멈춘다(엉뚱하게 읽지 않게).
"""
import base64
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
SAMPLE = ("좋은 아침이에요. 오늘은 한국경제 신문에서 꼭 알아 두면 좋을 기사 일곱 개를 쉽게 풀어 드릴게요. "
          "먼저 피이알이라는 말부터 볼게요. 회사가 1년에 버는 돈에 비해 주가가 몇 배인지를 나타내는 숫자예요.")


def key():
    import os
    if os.environ.get("GOOGLE_TTS_API_KEY"):  # 클라우드 예약 작업은 환경 변수로 받는다(2026-12-08 3단계)
        return os.environ["GOOGLE_TTS_API_KEY"]
    env = ROOT / ".env"
    for l in (env.read_text(encoding="utf-8") if env.exists() else "").splitlines():
        if l.startswith("GOOGLE_TTS_API_KEY="):
            return l.split("=", 1)[1].strip()
    sys.exit("GOOGLE_TTS_API_KEY 없음")


READ = {k: v for k, v in json.loads((HERE / "tts_read.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}


def speak(t):
    """화면 글자 → 읽는 말. 'ETF{이티에프}'는 중괄호 안을 읽고, 나머지 약자와 기호는 READ 표로 바꾼다."""
    t = re.sub(r"([^\s{}]+)\{([^{}]+)\}", r"\2", t)
    for k in sorted(READ, key=len, reverse=True):
        if k.startswith("%"):
            t = t.replace(k, READ[k])
        else:
            t = re.sub(rf"(?<![A-Za-z]){re.escape(k)}(?![A-Za-z])", READ[k], t)
    return t


def leftover(us):
    """읽는 말로 바꾼 뒤에도 남은 영어 낱말"""
    return sorted({w for _, t in us for w in re.findall(r"[A-Za-z]{2,}", speak(t))})


def units(md):
    """대본을 읽을 단위로 나눈다: 소제목 한 줄, 또는 문단 하나. [(종류, 글)], 종류는 'head'(소제목), 'para'(문단), 'gap'(여는 말과 마무리 자리, 쉼만).
    2026-12-08: 전에는 약 1400자씩 묶어 [pause]로 쉼을 넣었는데, 그러면 앱 가사의 줄 시간을 정확히 못 찾아 문단마다 따로 만든다."""
    out = []
    for block in md.split("\n\n"):
        b = block.strip()
        if not b or b.startswith("# ") or b.startswith("출처") or b.startswith("고른 기사"):
            continue
        if b.startswith("## "):
            h = b[3:].strip()
            # 여는 말, 마무리는 글 정리용 이름이라 읽지 않고 쉼만 둔다. 나머지 소제목은 말하듯 쓴 문장이라 그대로 읽는다.
            out.append(("gap", "") if h in ("여는 말", "마무리") else ("head", h))
        else:
            out.append(("para", b.replace("\n", " ")))
    return out


def synth(k, text, voice, mp3):
    body = {"input": {"markup": text},
            "voice": {"languageCode": "ko-KR", "name": f"ko-KR-Chirp3-HD-{voice}"},
            "audioConfig": {"audioEncoding": "MP3" if mp3.suffix == ".mp3" else "LINEAR16", "sampleRateHertz": 24000}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"x-goog-api-key": k, "Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:300]}")
    mp3.write_bytes(base64.b64decode(d["audioContent"]))


GAP = {"para": 0.6, "head": 1.4, "gap": 1.4}  # 단위 사이 쉼(초). 소제목 앞뒤는 길게


def join(wavs, kinds, out):
    """wav 조각을 쉼과 함께 이어 붙여 mp3 하나로. 단위마다 (시작, 끝) 초를 돌려준다(앱 가사 줄 시간에 씀)."""
    import wave
    rate, frames, times, t = 24000, [], [], 0.0
    def silence(sec):
        nonlocal t
        frames.append(b"\0\0" * int(rate * sec))
        t += int(rate * sec) / rate
    prev = None
    for w, k in zip(wavs, kinds):
        if prev is not None:
            silence(max(GAP[prev], GAP[k]))
        prev = k
        if w is None:
            times.append(None)
            continue
        with wave.open(str(w)) as f:
            assert f.getframerate() == rate and f.getnchannels() == 1 and f.getsampwidth() == 2
            data = f.readframes(f.getnframes())
        frames.append(data)
        times.append((round(t, 3), round(t + len(data) / 2 / rate, 3)))
        t += len(data) / 2 / rate
    raw = out.with_suffix(".wav")
    with wave.open(str(raw), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
        f.writeframes(b"".join(frames))
    # loudnorm은 소리 크기만 바꾸고 길이는 그대로라 위 시각이 맞는다
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5", "-ac", "1",
                    "-c:a", "libmp3lame", "-b:a", "64k", str(out)], check=True)
    raw.unlink()
    return times


def main():
    k = key()
    if sys.argv[1] == "--sample":
        d = HERE / "samples"
        d.mkdir(exist_ok=True)
        for v in sys.argv[2:]:
            synth(k, SAMPLE, v, d / f"{v}.mp3")
            print(v, "완료")
        print("쓴 글자 수:", len(SAMPLE) * len(sys.argv[2:]))
        return
    src = Path(sys.argv[1])
    voice = sys.argv[2] if len(sys.argv) > 2 else "Kore"  # 2026-12-08 성범 결정
    us = units(src.read_text(encoding="utf-8"))
    if leftover(us):
        sys.exit(f"읽는 말이 없는 영어가 있어요: {', '.join(leftover(us))}. 대본에 ETF{{이티에프}}처럼 붙이거나 news/tts_read.json에 더하세요")
    tmp = Path(tempfile.mkdtemp())
    wavs = []
    for i, (k_, t) in enumerate(us):
        if k_ == "gap":
            wavs.append(None)
            continue
        w = tmp / f"{i:03d}.wav"
        synth(k, speak(t), voice, w)
        wavs.append(w)
        print(f"{i + 1}/{len(us)}", flush=True)
    out = src.parent / f"news-{voice}.mp3"
    times = join(wavs, [k_ for k_, _ in us], out)
    # 단위별 시각: news/make_app_track.py가 가사 줄 시간을 정할 때 쓴다
    (src.parent / f"news-{voice}-units.json").write_text(json.dumps(
        [{"kind": k_, "text": t, "t": tm} for (k_, t), tm in zip(us, times)], ensure_ascii=False, indent=1), encoding="utf-8")
    print("저장:", out, "쓴 글자 수:", sum(len(speak(t)) for _, t in us))


if __name__ == "__main__":
    main()
