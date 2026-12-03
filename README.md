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

python scripts/convert_tables.py   # 엑셀 4개 → data/build/*.json + 검사 리포트
pytest                             # 테스트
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
data/
  source/            검수 끝난 엑셀 4개 (사람이 고침)
  build/             변환 스크립트가 만드는 JSON (손으로 안 고침)
scripts/
  convert_tables.py  엑셀 4개 → data/build/*.json (+ 표끼리 검사)
  convert/           파일별 변환 로직 · 공용 헬퍼 · 검사
engine/              추천 엔진 (단계별 모듈)
tests/               pytest
review/              결과 검수 시트
```

## 표를 고칠 때
1. `data/source/`의 엑셀을 고친다.
2. `docs/DECISIONS.md`의 '데이터 버전'을 갱신한다.
3. 변환 스크립트를 다시 돌린다.
