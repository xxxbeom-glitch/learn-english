# 어떻게 살아야 하나(How to Live) 본편 음성

- 대본: 루트 `철학_오디오북_전체대본 (1).md`(2026-11-30 증보판). 소제목(###)은 읽지 않음, 배경 음악 없음(추천안, 성범 확인 전).
- 엔진: 일레븐랩스 eleven_v4, `[calm]`, 연결 67a9ac48, flow `RyuWJQpgBhhAiOOFliza`. 소제목 단위로 나눠 생성.
- 목소리(2026-11-30 성범 지정): 남 A Madangsoe `jMTyLC5x4sqQhTtzmvDJ`(프롤로그, 1, 5, 9, 13장, 에필로그), 여 A `2obFZ2qzlHVHizboKKN9`(2, 6, 10, 14장), 남 B `wf0zZlKrRqrI37otTqRS`(3, 7, 11, 15장), 여 B `pMGmTiH3eBuKZ8CJ6GxY`(4, 8, 12장). 샘플은 `../howtolive-samples/`.
- 잇기: 시작에 책장 넘기는 효과음(모든 트랙 공통, `../downloads/FOLYProp-fast_turning_of_book-Elevenlabs.mp3` 앞 1.2초, -2dB(처음 +7dB였다가 11-30 성범 "인트로 너무 커"로 9dB 줄임), 성범 요청 2026-11-30, 모든 장에 넣기로 함) 뒤 쉼 약 1초, 소제목 사이 1.8초, 끝 2초, loudnorm -18 LUFS.

| 파일 | 트랙 | 목소리 | 길이 | 크레딧 |
|---|---|---|---|---|
| htl-00-prologue.mp3 | 프롤로그 | Madangsoe | 4분 26초 | 1,848 (4덩어리) |
| htl-01-montaigne.mp3 | 1장 몽테뉴 | Madangsoe | 11분 18초 | 4,861 (6덩어리) |
| htl-02-epictetus.mp3 | 2장 에픽테토스 | 여 A | 8분 33초 | 3,817 (5덩어리) |
| htl-03-aristotle.mp3 | 3장 아리스토텔레스 | 남 B | 9분 39초 | 4,596 (7덩어리) |
| htl-04-nietzsche.mp3 | 4장 니체 | 여 B | 11분 1초 | 4,557 (7덩어리) |
| htl-05-direction.mp3 | 5장 삶의 방향 | Madangsoe | 2분 24초 | 1,033 |
| htl-06-selfworth.mp3 | 6장 자존감 | 여 A | 2분 22초 | 1,013 |
| htl-07-courage.mp3 | 7장 용기 | 남 B | 2분 8초 | 975 |
| htl-08-future.mp3 | 8장 미래 | 여 B | 2분 24초 | 1,010 |
| htl-09-success.mp3 | 9장 성공 | Madangsoe | 2분 21초 | 988 |
| htl-10-friendship.mp3 | 10장 관계 | 여 A | 2분 18초 | 1,000 |
| htl-11-failure.mp3 | 11장 실패 | 남 B | 2분 3초 | 979 |
| htl-12-steady.mp3 | 12장 꾸준함 | 여 B | 2분 42초 | 1,132 |
| htl-13-inamori.mp3 | 13장 이나모리 가즈오 | Madangsoe | 2분 40초 | 1,156 |
| htl-14-dyson.mp3 | 14장 제임스 다이슨 | 여 A | 2분 21초 | 1,032 |
| htl-15-blakely.mp3 | 15장 사라 블레이클리 | 남 B | 2분 24초 | 1,175 |
| htl-16-gardner.mp3 | 16장 크리스 가드너 | 여 B | 3분 35초 | 1,534 |
| htl-17-rowling.mp3 | 17장 J. K. 롤링 | Madangsoe | 3분 26초 | 1,527 |
| htl-18-epilogue.mp3 | 에필로그 | Madangsoe | 6분 2초 | 2,523 (4덩어리) + 658 (1번 조각 다시) |
- 5~15장은 장마다 한 덩어리(대본에 소제목이 없음). 5장~에필로그 합계 14,016 크레딧(2026-11-30, 사용 96,656 / 한도 122,226, 남은 25,570).
- 2026-11-30 대본 (2)판: 16, 17장이 더해지고 프롤로그 3번 조각('마지막에는'→'이어서')과 에필로그 1번 조각(두 사람 문장 추가)이 바뀌어 그 두 조각도 다시 만듦(프롤로그 595). 옛 조각과 옛 트랙은 `raw/old-v1/`. 에필로그는 r6-17 → r6-19로 번호가 밀림. 이번 4,314 크레딧(사용 100,970, 남은 21,256).
- 만드는 법: `python build_track.py 출력.mp3 raw/조각...` (1장부터 이 스크립트, 프롤로그는 손으로 같은 값).
- 앱 넣기(2026-11-30): `python make_app_track.py 번호 영어제목 장이름 트랙.mp3 raw/조각...`이 `spikes/episode-01/audio/podcast/r6-NN.json`(가사 시간표, 11-30 성범 요청으로 문장 하나씩, 조각 안 쉼 가운데 문장 수만큼 골라 경계로 씀. 가사 글자는 `DISPLAY` 표로 읽기용 숫자로 바꿈: 십육 세기 → 16세기)과 `app/r6-NN.webm`(모노 32k)을 만든다. 생성 번호 기록은 `raw/gen-ids.txt`.
