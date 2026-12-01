# 노오룸 네이버 예약 감지기

네이버 예약 페이지에서 `컨설팅 예약` 문구가 새로 나타나면 Telegram으로 알림을 보냅니다.
GitHub Actions가 5분마다 실행합니다.

## 1. Telegram 봇 만들기
1. Telegram에서 `@BotFather`를 검색합니다.
2. `/newbot`을 보내고 안내에 따라 봇 이름과 username을 만듭니다.
3. 발급된 bot token을 복사합니다. 이 토큰은 비밀번호처럼 취급하세요.
4. 새로 만든 봇 채팅방을 열고 `/start`를 보냅니다.
5. 아래 주소에서 `chat.id`를 확인합니다. `YOUR_TOKEN`을 실제 토큰으로 바꿉니다.
   `https://api.telegram.org/botYOUR_TOKEN/getUpdates`
6. 결과의 `message.chat.id` 숫자를 기록합니다.

## 2. GitHub 저장소 만들기
1. GitHub에서 새 저장소(repository)를 만듭니다.
2. 무료 실행을 우선하면 Public 저장소를 선택할 수 있습니다. 코드와 상태 파일은 공개되지만 Telegram 토큰은 GitHub Secrets에만 저장합니다.
3. 저장소 기본 브랜치 이름은 `main`으로 설정합니다.
4. 이 폴더 안의 파일을 저장소 최상위에 업로드합니다. `.github/workflows/monitor.yml` 경로도 그대로 유지해야 합니다.

## 3. Telegram 비밀값 등록
저장소에서 Settings → Secrets and variables → Actions → New repository secret을 선택하고 다음 두 개를 추가합니다.
- `TELEGRAM_BOT_TOKEN`: BotFather가 발급한 토큰
- `TELEGRAM_CHAT_ID`: getUpdates에서 확인한 chat.id

토큰을 코드, README, 공개 이슈 또는 커밋에 직접 적지 마세요.

## 4. Actions 활성화 및 테스트
1. 저장소의 Actions 탭으로 이동해 workflow가 활성화되어 있는지 확인합니다.
2. `Nooroom booking monitor`를 선택합니다.
3. `Run workflow`를 눌러 최초 테스트를 실행합니다.
4. 실행 로그에서 `Item not found` 또는 `NEW ITEM FOUND`를 확인합니다.
5. 이후 `*/5 * * * *` 설정으로 5분 간격 실행이 예약됩니다.

## 동작 방식 및 주의
- 최초 실행 때 항목이 이미 있으면 즉시 알림을 보냅니다.
- 항목이 없는 상태에서 새로 나타날 때 1회 알림을 보냅니다.
- 항목이 사라졌다가 다시 나타나면 다시 알림을 보냅니다.
- 정상 페이지 로딩을 확인하지 못하면 '없음'으로 처리하지 않고 실행을 실패시킵니다.
- GitHub의 예약 실행은 부하에 따라 지연될 수 있어 정확히 5분마다 실행된다고 보장되지는 않습니다.
- 네이버 페이지 구조 변경, 접속 차단, 로봇 탐지 등에 따라 점검 코드 수정이 필요할 수 있습니다.
- 예약 항목 감지는 문구 `컨설팅 예약`을 기준으로 합니다. 실제 페이지에서 항목명이 다르게 노출되면 `TARGET_TEXT`를 수정해야 합니다.
- 자동 알림은 예약 오픈 감지용이며 예약을 자동으로 진행하거나 좌석/시간을 확보하지 않습니다.
