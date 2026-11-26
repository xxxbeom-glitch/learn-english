# 자기확언 팟캐스트 본편 (2026-11-26)

완성본: `affirmation-han-ambient.mp3` (6분 45초, 60문장, 192kbps 스테레오)

- 목소리: 일레븐랩스 Han(`AdcQV41LYGWog0GhBtnU`), eleven_v4, `[calm]`, 연결 67a9ac48, flow `JgF6MTWGayMCeHWSFEwD`
- 15문장씩 4번 생성(generations_count 1): 260 + 255 + 293 + 282 = **1,090크레딧**
- 원본: `raw/part-1.mp3`~`part-4.mp3`, 이어 붙인 목소리만: `raw/voice-joined.wav`
- 음악: `../affirmation-samples/music/ambient-meditation-aman-upputuri.mp3`(산 곡, 60초)를 8초씩 겹쳐 반복. 곡 자체가 앞뒤로 서서히 커지고 작아져서 겹친 그대로 더함.
- 섞기(샘플 C와 같음): 목소리 +4.8dB, 음악 -13dB, 음악 3초 먼저 서서히 시작, 끝 4초 서서히 줄임. 앞 1초, 문장 사이 약 4.6초(실측 4.3~4.7초), 끝 2초 쉼.
- 다시 만들기: `python build_affirmation.py`
- 대본은 성범이 준 글자 그대로(문장 끝 마침표만 붙임). 앱, R2, 커밋은 성범이 듣고 시킨 뒤에.

## 2026-11-26 고친 것

- 39번 "나는 전사의 심장과 용기를 갖고있어" 뺌(성범 요청): `build_affirmation.py`의 `DROP = {38}`. 59문장, 6분 38초. 문장 시각은 `raw/times.json`(60문장 그대로일 때 것은 `raw/times-all60.json`).
- 59번 '해결해'가 '해겨해'로 들려 그 문장만 세 번 다시 만듦(81크레딧, `raw/fix59/take-1~3.mp3`, 원래 소리 `original.mp3`). 성범이 1번을 골라 `take-1-cut.wav`를 `REPLACE = {58: ...}`로 끼움.
- 옛 완성본과 앱 소리는 `old-v1/`에 둠.
- 앱 소리: `ffmpeg -i affirmation-han-ambient.mp3 -c:a libopus -b:a 48k ../../spikes/episode-01/app/r4-01.webm`

## 2번 트랙 (2026-11-26)

- `build_affirmation_02.py`: 위 파일을 복사해 원본 `raw-02/part-1~3.mp3`(12문장씩, 647크레딧), 완성본 `affirmation-han-ambient-02.mp3`(4분 5초, 36문장). 문장 시각 `raw-02/times.json`.
- 앱 소리: `ffmpeg -i affirmation-han-ambient-02.mp3 -c:a libopus -b:a 48k ../../spikes/episode-01/app/r4-03.webm`
