# Side A 아침 경제 뉴스 해설과 주간 팟캐스트

처음 쓴 날: 2026-12-08 (성범 요청). 영어 앱 Side A에 붙이는 성범 개인용 한국어 섹션이에요.

## 1. 목적

- 한국경제 신문 지면에 실린 기사 중 꼭 알아야 할 것을 골라, 해설집처럼 쉽게 풀어 귀로 듣는다.
- 요약이 아니라 교육이다. 무슨 일인지, 어려운 말 풀이, 왜 중요한지, 내 돈과 어떤 관계인지까지 설명한다.
- ~~일요일에는 한 주의 이슈를 묶은 한국어 팟캐스트를 만든다.~~ (2026-12-08 성범 결정으로 하지 않음)

## 2. 정한 것

| 항목 | 정한 값 | 정한 날 |
|---|---|---|
| 자료 | 네이버 뉴스 한국경제 지면보기 `https://media.naver.com/press/015/newspaper?date=YYYYMMDD` (robots.txt 있음, 성범이 알고 진행) | 2026-12-08 |
| 분량 | 하루 15~20분. 깊게 다루는 기사 5개(각 3~4분) + 짧은 소식 2~3개(각 30초~1분), 대본 약 9,500자 (Kore 기준 약 480자가 1분) | 2026-12-08 |
| 목소리 | 구글 Cloud TTS Chirp 3 HD `ko-KR-Chirp3-HD-Kore` (여성, 또렷함) | 2026-12-08 |
| TTS 키 | `.env`의 `GOOGLE_TTS_API_KEY`, xxx.beom 체험판 프로젝트(My First Project). Chirp 3 HD 월 100만 자 무료, 넘으면 체험판 크레딧에서 빠짐(2027-02-08까지) | 2026-11-09 |
| 음성 방식 | 재생 때마다 API 호출이 아니라, 아침에 한 번 만들어 R2에 올린다 (설계 추천, 성범이 1단계 진행으로 받아들임) | 2026-12-08 |
| 앨범 | 월마다 앨범 하나, 앨범 안은 최신이 위 | 2026-12-08 |
| 실행 | PC가 꺼져도 되게 Claude 클라우드 예약 작업(routine), 구독 사용량 사용. 별도 충전 크레딧 아님 | 2026-12-08 |
| 알림 | 폰 푸시 알림. Firebase `fuckmyprojects`의 FCM, 주제 `sidea-news`로 보낸다(`news/send_push.py`). FCM은 무료 | 2026-12-08 |
| 섹션 이름 | 홈 선반 제목 **Morning Brief** (성범 선택) | 2026-12-08 |
| 주간 팟캐스트 | **만들지 않는다** (성범 "주간 팟캐스트는 하지 말고"). 처음 계획의 일요일 팟캐스트는 취소 | 2026-12-08 |
| 실행 시각 | 매일 **05:00 KST** 시작, 푸시는 **06:00 KST 고정** (성범 "같은 시간에 푸시받고 싶어서"). 만드는 데 10~20분이라 1시간 여유 | 2026-12-08 |
| 예외 | 월요일 05:00에 주간 사용량이 다 떨어져 못 돌면 **10:00에 다시 시작, 10:30에 푸시** (성범 요청). 지면이 없는 일요일은 돌지 않는다(한국경제는 일요일 신문이 없음, 확인 필요) | 2026-12-08 |
| 음성 엔진 | 일레븐랩스로 바꾸지 않는다. 하루 약 1만 자면 한 달 약 26만 크레딧이 들어 무료 티어(약 1만)로는 하루치뿐. 구글은 월 100만 자 무료 (성범 질문에 답함, 요금 숫자는 기억 기준이라 바꿀 때 다시 확인) | 2026-12-08 |

## 3. 대본 규칙

- 해설자는 존댓말 강사. 이름 부르기, 잡담 없이 친절하게.
- 숫자와 사실은 기사에 있는 것만 쓴다. 지어내지 않는다.
- 대본 글자는 앱 가사에 그대로 보인다. 그래서 영어 약자와 기호는 신문에 쓰는 대로 쓴다: ETF, PER, PBR, AI, LG, %(2026-12-08 성범 요청, "앱에 이티에프, 피이알로 보이니 이상해"). 단위는 한글로(달러, 원).
- 읽는 말은 음성 만들 때만 바뀐다: `news/tts_read.json` 표(ETF→이티에프, %→퍼센트 등). 표에 없는 약자는 대본에 `NVDA{엔비디아}`처럼 중괄호로 읽는 말을 붙인다(가사에는 중괄호 부분이 안 보임). 읽는 말이 없는 영어가 남으면 `build_tts.py`가 멈춘다.
- 회사와 사람 이름은 신문처럼 한글로 쓴다(테슬라, 엔비디아, 오픈AI).
- 투자 판단은 권하지 않고, 이해를 돕는 데서 멈춘다.
- 짜임: 여는 말(오늘 다룰 목록) → 깊게 다루는 기사 5개 → 짧게 듣는 소식 2~3개 → 마무리(깊게 다룬 5개를 한 줄씩 다시 정리).
- 기사별 소제목은 읽으니 말하듯 쓴다: "첫 번째 소식이에요. 미국 주식시장이 이제 하루 23시간 열려요." '여는 말', '마무리' 소제목은 읽지 않는다 (2026-12-08 성범 요청).

## 4. 코드

| 파일 | 하는 일 |
|---|---|
| `news/collect_hk.py` | 지면 목록과 본문을 모아 `news/data/YYYY-MM-DD/articles.json`에 저장 |
| `news/build_tts.py` | `script.md`를 Chirp 3 HD로 읽혀 mp3 한 개로 (64kbps 모노, 약 20분에 9MB). 2026-12-08부터 문단(소제목) 하나씩 요청해 쉼(문단 0.6초, 소제목 앞뒤 1.4초)을 넣어 잇고, 문단마다 시각을 `news-Kore-units.json`에 남긴다(앱 가사용). 전에는 1400자씩 묶어 가사 줄 시간을 정확히 못 찾았다 |
| `news/make_app_track.py` | `--tag A`면 `news/data/날짜/style-A/`의 시험안을 트랙 `n-YYYYMMDD-a`(제목 끝 " A안")로 만든다(`publish_news.py --tag A`로 올림). 그날 트랙을 앱용으로: 시간표 `spikes/episode-01/audio/news/n-YYYYMMDD.json`(가사 줄은 문장 하나씩, 문단 시각 안에서 쉼으로 문장 경계를 고름), 소리 `app/n-YYYYMMDD.webm`(Opus 24kbps), `news-albums.json`의 월 앨범에 트랙 추가. 부제는 두 번째 인자 |
| `news/send_push.py` | 푸시 보내기. 인증은 `SIDEA_FCM_KEY`(키 JSON 글자, 클라우드), `GOOGLE_APPLICATION_CREDENTIALS`(키 파일 경로), PC의 gcloud 로그인 순서 |
| `news/publish_news.py` | 그날 트랙 하나만 R2에 올린다. 지금 R2 판을 받아 뉴스 화 하나만 더하므로 PC 폴더가 없어도 된다. 올리는 것은 소리, content, albums, manifest 넷뿐이고 그 밖의 것이 끼면 멈춘다. `--dry`는 올리지 않고 파일만 만든다 |
| `news/news_pack.py` | 뉴스 화를 내용 묶음에 합치는 공용 코드. `data_pack.py`도 쓴다: PC에서 다른 앨범을 올릴 때 R2에만 있는 뉴스(클라우드가 올린 것)를 받아 합쳐서 지워지지 않게 한다 |
| `news/daily.py` | 클라우드 예약 작업의 순서: `check`(오늘 올라갔나), `collect`(지면이 없으면 코드 3), `build "부제"`(음성, 트랙, R2), `push [--late]` |

### 앱에 하루치를 넣는 순서 (2026-12-08 처음 함)

1. `python news/collect_hk.py 날짜` → 기사 골라 `script.md` 쓰기 → `python news/build_tts.py news/data/날짜/script.md`
2. `python news/make_app_track.py 날짜 "부제"`
3. `spikes/episode-01`에서 `build_page.py` → **올릴 목록 확인**(그날 `n-YYYYMMDD.webm` 하나뿐이어야 함, AGENTS.md 7번) → `upload_r2.py` → `build_pwa.py` → `publish_data.py`
4. 06:00에 `python news/send_push.py "Morning Brief" "12월 8일 아침 경제 해설이 올라왔어요"`

앱 쪽: 종류 `news`(홈 맨 위 선반, 앨범 안 최신이 위, EP 번호 없음), 월 앨범 이름 `뉴스 YYYY-MM`(들은 기록 열쇠라 바꾸지 않음), 표시 이름 '2026년 12월'. 뉴스 앨범은 `albums.json`이 아니라 `news-albums.json`에 두고 `data_pack.albums_line`이 합친다(매일 바뀌는 파일을 사람이 고치는 파일과 나눔). 화면은 [화면 문서](side-a-app-screens.md).

3단계에서 푼 것(2026-12-08): `publish_news.py`가 R2 판에 그날 뉴스만 더하고, `data_pack.py`가 PC에서 올릴 때 R2의 뉴스를 합친다. 푸시 키는 서비스 계정 `sidea-news-push`(FCM 보내기 권한만, 성범 동의)로 만들었고 PC 사본은 `signing/sidea-news-push.json`. 저장소가 공개라 `news/data/`, `news/samples/`(기사 본문, 대본, 음성)는 `.gitignore`로 뺐다. 한국경제는 일요일 지면이 없다(2026-12-06 일요일 0건, 12-05 토요일 98건 확인).

(옛 메모) 3단계 전에 풀 것: 위 순서는 PC 폴더 전체(`build_page.py`가 다른 앨범의 소리와 시간표를 다 읽음, 그중 많은 파일이 git에 없음)를 전제로 한다. 클라우드 예약 작업에서는 그 파일들이 없으므로, 뉴스만 따로 묶어 올리는 길(예: 그날 시간표만 기존 R2 내용 묶음에 더하기)을 만들어야 한다. 푸시도 클라우드에는 gcloud 로그인이 없어 서비스 계정 키가 필요하다(키 만들기는 성범 동의 후).

## 4-1. 클라우드 예약 작업 (3단계, 2026-12-08)

모델은 Opus 5.5(성범 선택). 저장소 `xxxbeom-glitch/learn-english`, 브랜치 `feat/english-voca-pwa`. 예약 작업은 커밋하지 않는다.

| 이름 | KST | cron(UTC) | 하는 일 |
|---|---|---|---|
| 뉴스 만들기 | 월~토 05:00 | `0 20 * * 0-5` | check → collect → 대본 쓰기 → build |
| 뉴스 푸시 | 월~토 06:00 | `0 21 * * 0-5` | `daily.py push` (올라갔을 때만) |
| 월요일 다시 만들기 | 월 10:00 | `0 1 * * 1` | 05:00에 못 했을 때만(check가 todo) 만들기 |
| 월요일 늦은 푸시 | 월 10:30 | `30 1 * * 1` | `daily.py push --late` (06:00 뒤에 올라간 날만) |

만든 예약 작업(2026-12-08, 연결 커넥터 없음 `clear_mcp_connections`). 고치거나 지우는 곳: https://claude.ai/code/routines

| 이름 | id | 허용 도구 |
|---|---|---|
| Side A 뉴스 만들기 (월~토 05:00) | `trig_01F6Zgs3NafjcyqeffsjZiU7` | Bash, Read, Write, Edit, Glob, Grep |
| Side A 뉴스 푸시 (월~토 06:00) | `trig_01LzdtmvkiKK9n6aLbmQ9vcp` | Bash, Read |
| 월요일 다시 만들기 (10:00) | `trig_01AEW1AgJED8pYFzeZcJ1uAa` | 만들기와 같음 |
| 월요일 늦은 푸시 (10:30) | `trig_01AtHfEG2QJA1RHWnfZgkNgr` | 푸시와 같음 |

넣은 글은 `news/routine_prompt.md`와 같다.

클라우드 환경 `sidea-news` (id `env_01MVcqmPTJU3vtdGTWXY7sAB`, 2026-12-08 Claude가 크롬으로 만들고 키 값만 성범이 넣음):

- 환경 변수: `GOOGLE_TTS_API_KEY`(`.env`와 같은 값), `CLOUDFLARE_API_TOKEN`(Cloudflare psblove88 계정의 토큰 `sidea-news-r2`, 권한 Workers R2 저장 공간 편집, 만료 없음), `SIDEA_FCM_KEY`(`signing/sidea-news-push.oneline.txt` 내용 한 줄)
- 네트워크: 제한(허용 주소만) + 패키지 관리자 허용. 허용 주소: `media.naver.com`, `n.news.naver.com`, `texttospeech.googleapis.com`, `oauth2.googleapis.com`, `www.googleapis.com`, `fcm.googleapis.com`, `api.cloudflare.com`, `pub-54e325ce90af4f1bad3644fc22432096.r2.dev`
- 준비 스크립트: ffmpeg 없으면 `apt-get install`, `pip install google-auth requests`, `npm install -g wrangler`
- 시험 실행(2026-12-08 15:10): 만들기는 키 두 개 확인 뒤 check가 done이라 바로 끝남(TTS와 R2 올리기는 아직 클라우드에서 안 돌려 봄), 푸시는 FCM 접수 성공

대본 형식(`news/data/<날짜>/script.md`, 공개 저장소에 없으므로 여기 적는다):

```
# 12월 8일 화요일 아침 경제 해설

출처: 한국경제 2026년 12월 8일 자 지면 (네이버 뉴스 지면보기)
고른 기사: A1 ..., A5 ... / ... / 짧은 소식: ...

## 여는 말
(오늘 다룰 다섯 이야기 목록. 읽지 않는 소제목)

## 첫 번째 소식이에요. (말하듯 쓴 한 줄 요약)
(3~4분 분량 해설)
... 다섯 번째까지 ...

## 이어서 짧게 듣는 소식 세 가지예요.
(각 30초~1분)

## 마무리
(깊게 다룬 다섯 개를 한 줄씩 다시 정리)
```

## 5. 진행 단계

1. PC에서 시험 (2026-12-08 끝: 26분 판을 들어 보고 15~20분, Kore로 정함. 19분 26초 판 만듦)
2. 앱 섹션과 푸시 알림, APK 다시 설치 (2026-12-08 끝: 홈 Morning Brief 선반과 2026년 12월 앨범, 12월 8일 트랙 R2 판 202612081151, S24+와 Z플립5에 APK 설치, S24+에서 시험 알림 도착과 눌러서 앨범 열림 확인)
3. 클라우드 환경(허용 주소: 네이버 뉴스, 구글 TTS, R2, FCM)과 비밀 키, 예약 작업(05:00 시작, 06:00 푸시, 월요일 예외 10:00/10:30) (2026-12-08 설정 끝: 환경과 예약 작업 4개, 시험 실행에서 키 확인과 푸시 성공. 첫 실제 만들기는 12-09 05:00)
4. 일주일 지켜보며 사용량과 품질 조정
