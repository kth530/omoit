# OMOIT (오모잇)

날씨 + 퍼스널컬러로 "실패 없이 무난한" 코디를 추천하고 무신사 검색으로 연결하는 웹 서비스. 김태현 · 김장원 2인 팀.

## 지금 단계
추천 엔진 v0 (Python). 웹 · 백엔드는 엔진 이후.

## 설치 · 실행

Python 3.11 이상. 가상환경은 프로젝트 안 `.venv`를 쓴다.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/convert_tables.py      # 엑셀 4개 → data/build/*.json + 검사 리포트
python scripts/make_review_sheet.py  # 대표 상황 30개 → review/engine_v0_review.xlsx
pytest                               # 테스트
```

검수용 뷰어 (조건을 바꿔 가며 코디를 보고 '이상함'을 메모한다):

```bash
pip install -r requirements-dev.txt   # streamlit 추가
streamlit run tools/viewer/app.py
```

메모는 `review/notes.csv`에 쌓인다 (커밋하지 않는다 — `.gitignore`).

퍼스널컬러 없이 먼저 볼 때는 뷰어 '검수 시트 상황 30개' 모드의 **'퍼스널컬러 쓰기' 토글을
끈 상태**(기본값)로 보거나, `python scripts/make_review_sheet.py --no-pc`로 뽑은
`review/engine_v0_review_no_pc.xlsx`를 본다.

## 같이 작업하기

### 처음 받는 사람 (clone → 뷰어까지)

```bash
git clone https://github.com/kth530/omoit.git
cd omoit
git checkout develop                  # 작업을 합치는 브랜치

python3 -m venv .venv                 # Python 3.11 이상 (팀은 3.13)
source .venv/bin/activate             # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt   # 엔진 + 뷰어(streamlit)

pytest                                # 다 통과하면 환경이 맞다
streamlit run tools/viewer/app.py     # 뷰어 (브라우저가 자동으로 열린다)
```

엑셀을 고칠 일이 없으면 `scripts/convert_tables.py`를 돌릴 필요가 없다 —
`data/build/`의 JSON이 저장소에 함께 들어 있어 뷰어 · 테스트가 바로 돈다.

`.venv/bin/streamlit run ...` 처럼 경로로 직접 불러도 된다 (activate 없이).

### PR 올리기 (고친 것을 합치는 방법)

`main` · `develop`에는 직접 커밋하지 않는다. **작업 하나에 브랜치 하나**를 만들고 PR로 합친다.
아래는 윈도우(명령 프롬프트) 기준이다. **git 명령 자체는 윈도우 · 맥이 같고**,
`::`로 시작하는 줄은 설명이라 치지 않아도 된다.

```bat
cd omoit

git checkout develop
git pull                              :: develop 최신 받기 (작업 시작 전에 꼭)

git checkout -b feature/점퍼-조합      :: 브랜치 만들기 (문서만 고치면 docs/...)

:: ... 파일을 고친다 ...

git add .
git commit -m "feat(data): 아우터 두 겹에 점퍼 조합 추가"
git push -u origin feature/점퍼-조합   :: 처음 올릴 때만 -u
```

push하면 터미널에 `Create a pull request ...` 주소가 뜬다. 그 주소를 열거나,
GitHub 저장소 화면 위쪽의 **Compare & pull request** 단추를 누른다.
`base: develop` ← `compare: 내 브랜치`인지 확인하고 **Create pull request**.

**PR을 고칠 때는 PR을 새로 만들지 않는다.** 같은 브랜치에서 고치고 `git add` →
`git commit` → `git push`만 하면 **열려 있는 PR이 자동으로 갱신된다.**

```bat
git add .
git commit -m "fix(data): 등급 오타"
git push                              :: PR이 알아서 바뀐다
```

- 하고 싶은 말이나 묻고 싶은 것은 **PR 댓글**로 쓴다 (어느 줄인지 집어서 달 수 있다)
- 머지된 뒤 다음 작업을 시작할 때는 **다시 `git checkout develop` → `git pull`** 부터

#### 언제 바로 머지해도 되나

| 내 PR이 | 머지 | 더 할 것 |
|---|---|---|
| **추천 결과를 바꾼다** (표 등급 · 엔진 규칙 · 아이템 · 색) | **상대방 Approve를 받고** 머지 | 설명 맨 위 **세 줄 요약** + 상대방을 **리뷰어로 지정** |
| **결과를 안 바꾼다** (버그 · 문서 · 도구 · 테스트) | **바로 머지해도 된다** | 결과가 안 바뀐다는 것만 설명에 적는다 |

이 규칙은 **두 사람에게 똑같이** 적용된다. 리뷰어는 태현 `@kth530` · 장원 `@kimarthurs`.

세 줄 요약은 PR을 열면 **칸이 미리 떠 있다** (`.github/pull_request_template.md`).

```text
바뀌는 것: 02 '상하의 조합'에서 반소매 셔츠 + 반바지를 '가능' → '기본'으로
이유: 여름 1순위가 '흰 반팔 + 검정 반바지' 한 벌뿐이라서
결과 변화: 90줄 중 26줄 (1순위 6줄)
```

'결과 변화'는 이 명령이 알려 준다. **0/90이 아니면 Approve를 받는다.**

```bat
python scripts/compare_runs.py develop
```

#### PR을 어떻게 묶나

- **같은 주제의 후속 수정은 머지 전이면 같은 PR에** 커밋을 더한다 (PR을 새로 만들지 않는다)
- **문서 · 정리만 바꾸는 작은 변경은 모아서 PR 하나로** 올린다

#### 커밋 작성자

커밋 작성자는 **자기 GitHub 계정**이어야 한다. 받은 직후 한 번만 맞춰 두면 된다.

```bat
git config user.name  내GitHub아이디
git config user.email 내이메일
```

AI 도구를 쓰더라도 **AI 이름으로 커밋하지 않고 `Co-Authored-By`도 넣지 않는다** —
GitHub Insights가 공동 작성자를 기여자로 세기 때문이다.

#### 파일을 어디에 둘까

| 넣을 곳 | 무엇을 |
|---|---|
| `data/source/` | **엑셀 원본 4개만.** 여기 있는 엑셀이 표의 원본이고, 다른 파일은 넣지 않는다 |
| `data/build/` | **직접 넣지 않는다.** `python scripts/convert_tables.py`가 엑셀을 읽어 만드는 JSON이다 |
| `scripts/` | 돌려 쓰는 스크립트(.py) |
| `docs/` | 초안 · 합의한 내용 · 정리한 문서(.md) |
| `review/` | 검수 시트 · 메모. 시트는 자동 생성이라 직접 고치지 않는다 |

엑셀을 고쳤으면 `python scripts/convert_tables.py`를 돌려 `data/build/`까지 같이 커밋한다.
그래야 다른 사람이 받아서 바로 돌릴 수 있다.

#### 코드에 내 컴퓨터 경로를 쓰지 않는다

`C:\Users\...` 같은 경로는 다른 사람 컴퓨터에서 안 돈다. **저장소를 기준으로 한 상대 경로**를 쓴다.

```python
# 이렇게 쓰지 않는다
wb = load_workbook(r"C:\Users\jangwon\Desktop\omoit\data\source\03_color_pairs.xlsx")

# 이렇게 쓴다 (이 파일이 어디 있든 저장소 뿌리를 찾아서 연다)
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
wb = load_workbook(ROOT / "data" / "source" / "03_color_pairs.xlsx")
```

#### AI 도구를 쓸 때

Claude Code · Codex 같은 도구를 쓰면 저장소의 `AGENTS.md`(와 폴더마다 있는 `AGENTS.md`)를
읽고 이 규칙들에 맞춰 준다 — 브랜치 이름, 커밋 메시지, 파일 위치, 엑셀을 직접 저장하지 않는 것까지.
따로 설명하지 않아도 되고, 도구가 규칙과 다르게 하면 그게 신호다.

### 검수 결과 남기기

- **배포된 사이트에서 적으려면** 앱 Settings → Secrets에 `github_token = "..."` 한 줄을 넣는다.
  그러면 뷰어에서 '이상함'과 메모를 적고 **저장을 누르는 것만으로 '검수' 라벨 이슈가 바로
  올라간다** (GitHub에서 Submit을 다시 누르지 않아도 된다). 토큰은 `omoit` 저장소의
  Issues 쓰기 권한만 주면 되고, 저장소에는 넣지 않는다. 로컬에서 쓰려면
  `.streamlit/secrets.toml`이나 환경변수 `GITHUB_TOKEN`에 둔다 (둘 다 `.gitignore`)
- **케이스별로 적어 두려면** 검수 시트(`review/engine_v0_review.xlsx`)의 노란 칸에 적고
  `python scripts/review_notes.py --from-sheet`를 돌린다 → `review/case_notes.csv`에 모인다.
  **이 CSV가 메모의 원본이고 커밋한다** — 시트는 자동 생성이라 다시 뽑으면 손으로 적은 것이
  날아가지만, CSV에 모아 두면 다시 뽑아도 그 줄에 메모가 다시 붙는다 (코디가 바뀐 줄이면
  "메모를 적을 때의 코디"를 같이 보여 준다). 쌓인 메모는 `--list`로 본다
- **로컬**이면 뷰어에서 '이상함' + 메모 → `review/notes.csv` →
  `python scripts/review_notes.py --from-viewer`로 같은 CSV에 모은다
- **클라우드**(배포된 뷰어)는 파일이 남지 않는다 → 토큰이 있으면 저장만 눌러도 이슈가
  올라가고, 없으면 칸이 채워진 **이슈 작성 화면**을 연다 (마지막 Submit은 사람이)
- 둘이 정해야 하는 것은 **'의논'** 이슈로 (선택지 · 각자 의견 · 관련 결정 번호)

이슈 템플릿은 `.github/ISSUE_TEMPLATE/`에 있다 (`검수 메모` · `의논`).

### 배포된 뷰어 (Streamlit Community Cloud)

| | |
|---|---|
| 브랜치 | `develop` (푸시하면 자동으로 다시 뜬다) |
| 진입 파일 | `tools/viewer/app.py` |
| 의존성 | `tools/viewer/requirements.txt` — 클라우드는 **진입 파일 폴더 → 저장소 뿌리** 순서로 찾고 처음 하나만 쓴다 |
| Python | 배포할 때 Advanced settings에서 고른다 (기본 3.12, 팀은 3.13). `.python-version` · `runtime.txt`는 무시된다 |
| 메모 | 저장되지 않는다 → 이슈로 (위 '검수 결과 남기기') |

저장소가 비공개라 **보는 사람도 초대**가 필요하다 (앱 Settings → Sharing). 무료 워크스페이스는
비공개 앱을 하나만 둘 수 있고, 아무도 안 보면 앱이 잠든다 (열면 다시 깨어난다).

추천 한 번 돌려 보기:

```python
from engine.recommend import Request, recommend
recommend(Request(temp_min=8, temp_max=17, sex="여성", skin="중간 피부",
                  personal_color="모름", styles=("캐주얼",)))
```

`scripts/convert_tables.py`는 `data/source/`의 엑셀을 **읽기만** 한다. 같은 엑셀이면 항상 같은 JSON이 나온다.

## 폴더
```
AGENTS.md            에이전트 규칙 원본 (Codex · Claude Code 공통)
CLAUDE.md            AGENTS.md를 불러옴 + Claude 전용 몇 줄
<폴더>/AGENTS.md     폴더별 규칙 (CLAUDE.md는 @AGENTS.md 한 줄)
docs/
  PRODUCT.md         문제 정의 · 대상 · 핵심 흐름 · 범위 · 지표 · 용어
  engine-design.md   엔진이 하는 일 · 처리 순서 · 정렬 방식
  DECISIONS.md       정해진 것 (엑셀 밖 결정 포함) · 데이터 버전
  OPEN_QUESTIONS.md  아직 안 정한 것
  NEXT.md            다음 세션이 이어서 할 일 · 주의점
data/
  source/            검수 끝난 엑셀 4개 (사람이 고침)
  build/             변환 스크립트가 만드는 JSON (손으로 안 고침)
scripts/
  convert_tables.py      엑셀 4개 → data/build/*.json (+ 표끼리 검사)
  convert/               파일별 변환 로직 · 공용 헬퍼 · 검사
  make_review_sheet.py   대표 상황 30개 → review/ 엑셀
  make_direction_draft.py 03 '조건' 방향 → docs 초안
tools/
  viewer/                검수용 뷰어 (Streamlit) — app.py · look_template.html
                         requirements.txt = 클라우드 배포용 의존성
.github/ISSUE_TEMPLATE/  이슈 템플릿 (검수 메모 · 의논)
engine/
  config.py      표에 없는 상수 + 엑셀과 다른 결정 (D-xx · T-xx)
  load.py        data/build 읽기 · 색인
  weather.py     0단계 날씨 해석
  candidates.py  1단계 후보 거르기
  outfit.py      2~4단계 상하의 · 아우터 · 신발 · 소품
  color.py       5단계 색 입히기 (R1~R9 · P1~P6)
  warmth.py      6단계 따뜻함 검사
  rank.py        7단계 정렬 · 3개 고르기
  recommend.py   전체를 잇는 recommend()
tests/                 pytest (단계별)
review/                결과 검수 시트 (엑셀)
```

## 표를 고칠 때
1. `data/source/`의 엑셀을 고친다.
2. `docs/DECISIONS.md`의 '데이터 버전'을 갱신한다.
3. 변환 스크립트를 다시 돌린다.
