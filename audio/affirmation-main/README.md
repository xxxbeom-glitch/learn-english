# 자기확언 팟캐스트 본편 (2026-11-26)

완성본: `affirmation-han-ambient.mp3` (6분 45초, 60문장, 192kbps 스테레오)

- 목소리: 일레븐랩스 Han(`AdcQV41LYGWog0GhBtnU`), eleven_v4, `[calm]`, 연결 67a9ac48, flow `JgF6MTWGayMCeHWSFEwD`
- 15문장씩 4번 생성(generations_count 1): 260 + 255 + 293 + 282 = **1,090크레딧**
- 원본: `raw/part-1.mp3`~`part-4.mp3`, 이어 붙인 목소리만: `raw/voice-joined.wav`
- 음악: `../affirmation-samples/music/ambient-meditation-aman-upputuri.mp3`(산 곡, 60초)를 8초씩 겹쳐 반복. 곡 자체가 앞뒤로 서서히 커지고 작아져서 겹친 그대로 더함.
- 섞기(샘플 C와 같음): 목소리 +4.8dB, 음악 -13dB, 음악 3초 먼저 서서히 시작, 끝 4초 서서히 줄임. 앞 1초, 문장 사이 약 4.6초(실측 4.3~4.7초), 끝 2초 쉼.
- 다시 만들기: `python build_affirmation.py`
- 대본은 성범이 준 글자 그대로(문장 끝 마침표만 붙임). 앱, R2, 커밋은 성범이 듣고 시킨 뒤에.
