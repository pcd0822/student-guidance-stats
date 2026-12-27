# CLAUDE.md — 생활지도·학생선도 통계

Claude Code 가 이 저장소에서 일할 때 먼저 읽는 문서입니다. 사람이 읽는 설치·이어 하기 안내는 `docs/HANDOFF.md`, 업무 규칙(원래 작업 지시서를 개인정보 없이 줄인 것)은 `docs/SPEC.md` 에 있습니다.

## 사용자와 대화 방식

- 사용자는 고등학교 교사이고, 이 앱을 학교 업무용 윈도우 컴퓨터에서 씁니다. 개발자는 아닙니다.
- **모든 답변·안내·화면 문구는 한국어 합니다체**로 씁니다.
- 선택할 게 있으면 번호를 붙인 선택지와 권장안을 내고, 사용자가 고르면 진행합니다. 땜질보다 구조적인 해결을 좋아합니다.
- 작업을 마치면 로컬에서 테스트·빌드로 확인한 다음, 무엇을 고쳤고 학교 컴퓨터에서 무엇을 하면 되는지 짧게 알립니다.

## 절대 지킬 것 (개인정보)

- 학생 자료는 그 컴퓨터 안에만 둡니다. 외부 서버나 CDN 을 부르는 코드는 넣지 않습니다. 첫 설치 때 패키지를 내려받는 것만 예외입니다.
- 진짜 학생·교사 이름, 학교 이름이 든 것은 **git 에 넣지 않습니다**. `.gitignore` 에 이미 들어 있습니다.
  - `reference/*.xlsx`: 나이스 샘플
  - `reference/minutes_template.hwpx`: 원본 회의록
  - `생활지도_학생선도_데스크톱앱_프롬프트.md`: 원래 작업 지시서
  - `data/`: 앱 DB
- 커밋 전에는 `git diff --cached` 로 올라갈 내용에 실명이 없는지 훑어봅니다. 테스트와 예시에는 지어낸 이름(홍길동, 김철수 등)만 씁니다.
- 기본 양식 `app/templates/minutes_template.hwpx` 는 형식만 남긴 빈 양식입니다. `tests/test_minutes.py` 가 이를 지킵니다.
- 화면 스크린샷은 실명이 보이므로 저장소에 넣지 않습니다.

## git·배포 흐름

- 원격 저장소는 `https://github.com/pcd0822/student-guidance-stats` 이고 공개입니다. 기본 브랜치는 `main` 입니다.
- 커밋 작성자는 반드시 `pcd0822 <224205797+pcd0822@users.noreply.github.com>` 로 합니다. 새 컴퓨터에서는 저장소 안에서 `git config user.name` / `user.email` 을 먼저 맞춥니다.
- **커밋은 Claude 가 하고, Push 는 사용자가 GitHub Desktop 에서 누릅니다.** 커밋은 사용자가 하자고 할 때만 합니다.
- 새 판을 내는 순서:
  1. `app/__init__.py` 의 `__version__` 을 올립니다.
  2. `cd frontend && npm run build` 로 화면을 빌드합니다. 결과 `app/static` 도 커밋합니다.
  3. 테스트를 돌리고 커밋합니다. 사용자가 Push 합니다.
  4. GitHub Actions `check` 가 깨끗한 윈도우·맥에서 설치·테스트·앱 창 시험을 합니다.
  5. 통과하면 `release` 가 `v{__version__}` 릴리스와 `GuidanceStats-install.zip` 을 자동으로 만듭니다.
  6. 학교 컴퓨터에서는 바탕 화면의 「생활지도 통계 업데이트」를 누르면 됩니다. `data/` 는 남습니다.
- Actions 상태를 볼 때 GitHub API 를 짧은 간격으로 계속 부르면 요청 한도가 바닥납니다. 간격을 길게 두거나 `git ls-remote` 나 릴리스 내려받기 주소로 확인합니다.
- 버전 기록:

  | 판 | 바뀐 것 |
  |---|---|
  | 1.0.0 | 첫 판 |
  | 1.0.1 | pandas 를 빼서 학교 PC 설치 오류를 고침 |
  | 1.0.2 | 여러 달 파일을 한 번에 올림, 제외 일괄 추가 |
  | 1.0.3 | pywebview recursion 문제를 고침 |
  | 1.0.4 | 학생 관리(학적), 제외 처리 개선, 저장 표시·스피너 |
  | 1.0.5 | 미인정 현황 공유(교내망 링크·공유 파일), xlsx·PDF 내려받기 |
  | 1.0.6 | 검은 창 없이 켜기(바로 가기 → start.vbs → pythonw -m app --launcher) |
  | 1.0.7 | 업데이트 실행 거부 고침(내려받기를 installer/get.ps1 로 옮김), 대상자 명단 학번순·「대상자 됨」 기준 통일, 제외 처리에 「제외 등록이 없는 대상자」 |
  | 1.0.8 | 회의록에 항목 추가(1.·3. 아래 n) 줄, 4.·5. 큰 항목), 저장 창에서 이름을 고쳐도 확장자 유지 |

## 구조

```
app/__init__.py      __version__
app/__main__.py      실행 진입점: pywebview 창 / --browser / --no-open / --window-selftest N
app/server.py        FastAPI 엔드포인트, SPA 정적 파일 제공
app/service.py       DB 업무 로직(대시보드·제외·생활지도·회의록·개인별 통계)
app/rules.py         생활규정 엔진(순수 함수, settings.rules 만 읽음)
app/alerts.py        「서류에 없는 내역」 알림
app/roster.py        학생 관리(학적 상태·위기관리·비고, 명단 동기화·붙여넣기)
app/parse_neis.py    나이스 원본 파서(xlsx / xls / HTML 위장 xls)
app/minutes.py       hwpx 생성(양식 section0.xml 복사·수정)
app/report.py        미인정 출결 현황표 자료(공유 화면·공유 파일·xlsx 가 함께 씀)
app/share.py         교내망 링크 공유 서버(본 서버와 따로, 읽기 전용 주소 3개만)
app/templates/share_view.html  담임용 공유 화면(바닐라 JS, 외부 주소 없음, live/file 두 방식)
app/db.py            SQLite 스키마(data/app.db)
frontend/src/        React 18 + Vite 5 + TS + Tailwind 3 (pages/, components/ui.tsx, lib/api.ts)
tests/               pytest(59개). 샘플 xlsx 가 없으면 일부는 건너뜀
scripts/             bootstrap.ps1(윈도우 실행 준비), install.ps1(설치·업데이트·바로 가기)
installer/           install.bat + README.txt → 릴리스 zip
start.sh / start.command / start.bat   실행 스크립트
start.vbs            윈도우 바탕 화면 바로 가기가 부름(검은 창 없음). .venv 가 없으면 start.bat 창으로
.github/workflows/   check.yml, release.yml
```

## 개발 명령

```bash
./start.sh                                   # 처음 실행: .venv 를 만들고 앱 실행 (Python 없으면 uv 로 .tools/ 에 설치)
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                # 테스트
.venv/bin/python -m app --no-open --port 8765
.venv/bin/python -m app --window-selftest 30
cd frontend && npm install && npm run dev    # /api → 8765 프록시
cd frontend && npm run build                 # app/static 에 빌드(커밋 대상)
```

윈도우에서는 `.venv\Scripts\python.exe` 를 씁니다.

## 이미 겪은 함정 (다시 밟지 말 것)

- **학교 PC 에는 컴파일러가 없고, 최신 Python 에 맞는 휠이 없는 패키지가 있습니다.** 패키지를 새로 넣을 때는 순수 Python 이거나 cp313 이상 윈도우 휠이 있는 것만 씁니다. pandas 는 이 문제로 뺐습니다.
  - pip 에는 `--prefer-binary --only-binary=lxml,pydantic-core,cffi,pyobjc-core` 를 줍니다.
  - 실패하면 Python 3.13 으로 다시 시도합니다.
- **PowerShell 5.1 의 함정**
  - .ps1 은 UTF-8 BOM + CRLF 로 저장합니다. .bat 은 ASCII + CRLF 로만 씁니다(한글 금지).
  - stderr 출력이 오류로 취급되므로 `$ErrorActionPreference='Continue'` 를 씁니다.
  - 함수 안의 명령 출력은 반환값이 되어 버립니다. `| Out-Host` 로 돌립니다.
  - `.gitattributes` 에서 `*.bat`, `*.ps1` 은 `-text` 입니다.
- **pywebview js_api** 객체의 공개 속성은 JS 쪽으로 재귀 노출됩니다. 창 객체는 `self._window` 처럼 밑줄 속성으로 둡니다. `tests/test_window_api.py` 와 `--window-selftest` 가 이것을 확인합니다.
- **CI 의 학교 PC 흉내**: `check.yml` 은 vswhere 를 숨겨 컴파일러가 없는 상태를 만들고, `GS_FORCE_MANAGED` / `GS_SIMULATE_NO_WHEEL` 로 대체 경로를 시험합니다. 설치 관련 코드를 바꾸면 이 검사가 그대로 통과해야 합니다.
- **화면 코드**
  - 옛 WebView 를 위해 정규식 lookbehind 를 쓰지 않습니다.
  - 컴포넌트 기본 스타일은 `:where(...)` 로 낮춰 Tailwind 유틸리티가 이기게 합니다.
- **openpyxl** 은 read_only 모드로 열면 나이스 파일이 `[[None]]` 으로 읽힙니다. 일반 모드로 엽니다.
- **hwpx 생성 규칙**
  - mimetype 은 zip 의 첫 항목, 무압축(STORED)으로 넣습니다.
  - 고친 문단의 `linesegarray` 는 지웁니다.
  - 표의 rowCnt·colCnt·cellAddr·cellSpan·열 너비 합을 맞춥니다.
  - 표2 하나에는 학생 3명까지만 둡니다.
  - 한글 프로그램으로 직접 열어 보는 확인은 사용자가 합니다.
- 큰 경로에 `rm -rf` 를 쓰면 안전 검사에 막힙니다. 임시 작업은 새 폴더에서 합니다.
- **공유 서버 시험**은 `GS_SHARE_HOST=127.0.0.1` 로 돌립니다(`tests/test_share.py`). 0.0.0.0 으로 열면 개발 PC 에 윈도우 방화벽 창이 뜹니다.
- `components/ui.tsx` 의 `Field` 는 `<label>` 이라 안에 버튼(칩)을 넣으면 제목 글자를 눌렀을 때 첫 버튼이 눌립니다. 칩 묶음은 div 로 감쌉니다(`ReportShare.tsx` 의 `Row`).
- **DB 는 마이그레이션이 없습니다**(`CREATE TABLE IF NOT EXISTS` 만). 새 표는 괜찮지만 기존 표에 열을 더하면 이미 쓰는 학교 PC 에서 업데이트 뒤 오류가 납니다. 열을 더할 때는 `ALTER TABLE … ADD COLUMN` 을 함께 넣습니다. 설정값은 `settings` 표의 키로 두면 안전합니다(공유 설정 `share` 처럼).
- **install.bat 에 내려받기 명령을 한 줄로 넣지 않습니다(v1.0.7)**: `powershell -Command "… Invoke-WebRequest … & powershell -File …"` 처럼 내려받아 실행하는 명령 줄은 보안 프로그램이 실행 자체를 막습니다("Access is denied", 종료 코드 5 — V3 Lite 가 깔린 PC 에서 재현). 내려받기는 `installer/get.ps1` 에 두고 bat 은 `-File` 로만 부릅니다. `tests/test_installer.py` 가 지키고, 릴리스 zip 에 get.ps1 이 함께 들어갑니다. CI 는 `GS_SOURCE` 로 내려받기를 건너뛰므로 이 경로는 개발 PC 에서 `GS_DEST` 를 임시 폴더로 두고 직접 돌려 봅니다.
- **대상자 명단의 「대상자 됨」(v1.0.7)**: 명단과 같은 달로, 아직 확인하지 않은 알림만으로 `alerts.became_target` 이 그때그때 계산합니다. `exclusion_alerts.became_target` 열(학년도 전체 달 기준)은 제외 처리 화면의 알림 목록·엑셀에만 씁니다. 명단은 학번 오름차순 하나입니다.
- **회의록에 손으로 더한 항목(v1.0.8)**: `meetings.payload`(JSON)의 `referred_extra`(1. 아래 2)부터), `plan_extra`(3. 아래 3)부터), `extra_sections`(`{title, items}`, 4.부터)에 둡니다. 옛 회의록에는 이 키가 없으므로 화면과 `app/minutes.py` 둘 다 없으면 빈 목록으로 읽습니다. hwpx 에는 빈 줄을 넣지 않고 번호를 이어 붙입니다. 심의 내용의 줄을 늘릴 때는 `render_section` 의 `new` 목록에 문단을 더하면 칸 높이가 함께 계산됩니다.
- **저장 창(v1.0.8)**: `JsApi.save_file` 은 `file_types` 를 줍니다. 형식을 주지 않으면 윈도우 저장 창이 「모든 파일」이 되어, 이름을 고칠 때 확장자가 빠진 파일(한글에서 열리지 않는 hwpx)이 저장됩니다. 그래도 빠지면 `keep_extension` 이 원래 확장자를 붙이고, 같은 이름이 있으면 덮어쓰지 않고 (2) 를 붙입니다.
- **검은 창 없이 켜기(v1.0.6)**: 바로 가기 → `wscript start.vbs` → `pythonw -m app --launcher`. pythonw 는 `sys.stdout` 이 None 이라 출력은 `data/launch.log` 로 돌리고, 켜지 못하면 알림 상자를 띄웁니다. 패키지 설치가 필요하면(`.venv/.requirements.sha256` 이 `bootstrap.ps1` 의 Get-ReqHash 와 다르면) 또는 pywebview 를 못 쓰면 보이는 `start.bat` 창으로 넘기고, `GS_HANDOFF` 로 되풀이를 막습니다. 브라우저 모드는 서버를 끌 창이 필요하므로 언제나 start.bat 창에서 돕니다. `requirements_hash` 는 `tests/test_launcher.py` 가 PowerShell 값과 대조합니다.

## 이미 확정된 결정

- 회의록을 「확정」하면 **기준 월**까지 누적을 초기화합니다. 회의 날짜의 달이 아닙니다.
- 미인정 현황 공유(v1.0.5)는 **원자료 + 제외된 달 회색 표시**입니다. 「제외 반영 환산」 은 제외만 반영하고 생활지도 초기화는 반영하지 않습니다.
- 공유 방식은 두 가지를 고를 수 있습니다: ① 교내망 링크(`http://<IP>:8790/s/<암호키>`, 담당자 앱이 켜져 있을 때만, 새 주소 만들기로 옛 주소 차단) ② 공유 파일(자료를 담은 HTML 한 파일). 클라우드 공유는 개인정보 원칙상 하지 않습니다.
- 위기관리학생은 회의록 표2(위반 사항)에는 남기고, 표3(지도 대상)에서는 뺍니다.
- 여러 달을 한 기간으로 받은 나이스 파일(예: 3/1~10/31)은 달별로 나눌 수 없어 받지 않습니다. 달마다 한 파일씩 여러 개를 올립니다.
- 제외 처리의 달 칩은 그 학생에게 미인정이 있는 달만 고를 수 있습니다.
- 학생 관리에는 학적 상태+변동일, 위기관리학생, 비고, 직접 추가·붙여넣기 등록이 있습니다. 자퇴·전출 등은 변동 달부터 학년도 끝까지 제외로도 등록할 수 있습니다.
- 디자인은 `pcd0822/homeroom_manager` 의 `DESIGN.md` 를 따르고, 색만 먹색·청록·인주색으로 바꿨습니다. 자세한 값은 `docs/SPEC.md` 에 있습니다.
