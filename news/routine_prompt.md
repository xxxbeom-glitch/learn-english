# 클라우드 예약 작업에 넣는 글 (2026-12-08)

예약 작업을 고치면 이 파일도 같이 고친다. `{MODE}` 자리만 작업마다 다르다.

## 뉴스 만들기 (월~토 05:00, 월 10:00)

```
Side A 앱의 '아침 경제 뉴스 해설' 오늘(한국 시간) 하루치를 만들어 R2에 올리는 작업이에요.
지켜야 할 것: git 커밋, 푸시, 브랜치 바꾸기 금지. news/data 안의 파일은 저장소에 올리지 않아요(신문 저작권). 환경 변수 값(키)을 화면이나 로그에 찍지 않아요. 유료 API는 구글 TTS 하나만 써요(build 단계 1번).

0. 준비: `which ffmpeg || (sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg)`, `pip install -q google-auth requests`. 환경 변수 GOOGLE_TTS_API_KEY, CLOUDFLARE_API_TOKEN 이 비어 있지 않은지만 확인(값은 찍지 않음). 비어 있으면 멈추고 그렇게 보고해요.
1. `python3 news/daily.py check` 가 done 이면 "이미 올라감"으로 끝내요.
2. `python3 news/daily.py collect` 가 코드 3(no-paper)이면 "오늘 지면 없음"으로 끝내요. (기사 본문을 모으는 데 2분 넘게 걸려요. 끝날 때까지 기다려요.)
3. 먼저 docs/superpowers/specs/side-a-news.md 전체(2번 분량, 3번 대본 규칙, 4-1번 대본 형식)와 docs/superpowers/specs/side-a-rules.md 의 해설 규칙을 읽어요. 그다음 news/data/<오늘 YYYY-MM-DD>/articles.json(한국경제 오늘 지면 기사, page는 면 번호)에서 꼭 알아야 할 기사를 골라 news/data/<오늘>/script.md 를 써요.
   - 깊게 다루는 기사 5개(각 3~4분) + 짧은 소식 2~3개(각 30초~1분). 대본 약 9,500자. 해설자는 존댓말 강사, 이름 부르기와 잡담 없음.
   - 숫자와 사실은 기사 본문에 있는 것만. 지어내지 않아요. 투자 권유 없이 이해를 돕는 데서 멈춰요.
   - 대본 글자는 앱 가사에 그대로 보여요. 영어 약자와 기호는 신문처럼 그대로(ETF, PER, AI, %), 단위는 한글로(달러, 원). 읽는 말은 build가 news/tts_read.json 으로 바꿔요. 표에 없는 약자는 NVDA{엔비디아}처럼 중괄호로 읽는 말을 붙여요. 소제목은 말하듯이("첫 번째 소식이에요. ...").
   - 다 쓰고 나서 기사 본문과 숫자를 한 번 더 대조해요.
4. `python3 news/daily.py build "부제"` — 부제는 깊게 다룬 기사 두 개를 짧게 이은 것 + " 외"(예: "나스닥 23시간, 테슬라 합병 무산 외"). 이 단계가 음성을 만들고(구글 TTS), 앱 트랙을 만들고, R2에 올려요. 출력의 '올릴 목록'이 4개(audio/n-..., data/content-..., data/albums-..., data/manifest.json)가 아니면 스크립트가 스스로 멈춰요. '읽는 말이 없는 영어'로 멈추면 대본에 중괄호 읽기를 붙이고 다시 돌려요.
5. 끝에 보고: 고른 기사 제목, 대본 글자 수, 음성 길이, 새 판 번호. 푸시는 이 작업에서 보내지 않아요(06:00 작업이 보내요).
{MODE}
```

- 05:00 작업의 `{MODE}`: 빈 줄
- 월요일 10:00 작업의 `{MODE}`: "이 작업은 월요일 05:00 작업이 사용량 부족으로 못 돌았을 때를 위한 예비예요. 1번 check가 done이면 아무것도 하지 말고 끝내요."

## 뉴스 푸시 (월~토 06:00, 월 10:30)

```
Side A 아침 경제 뉴스 푸시 알림만 보내는 작업이에요. git 커밋, 푸시 금지. 키 값을 찍지 않아요.
1. `pip install -q google-auth requests`
2. `python3 news/daily.py push{LATE}` 를 한 번 실행하고, 출력을 그대로 보고해요. 다른 일은 하지 않아요.
```

- 06:00: `{LATE}` 없음. 월요일 10:30: ` --late`
