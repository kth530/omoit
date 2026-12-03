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

메모는 `review/notes.csv`에 쌓인다.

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
