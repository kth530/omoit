# review/ 규칙

- **자동 생성 폴더다. 직접 고치지 말 것** — 엑셀 시트는 `python scripts/make_review_sheet.py`(퍼컬 없는 판은 `--no-pc`)로 다시 뽑는다.
- `notes.csv`(뷰어 메모)는 커밋하지 않는다 (`.gitignore`) — 사람마다 다른 임시 메모다.
- **`case_notes.csv`는 예외다 — 사람이 적고 커밋한다.** 케이스별(상황 번호 · 순위) 검수
  메모의 **원본**이고, 시트를 다시 뽑을 때 `make_review_sheet.py`가 이 파일을 읽어
  노란 칸을 채운다. 시트나 뷰어에 적은 것은
  `python scripts/review_notes.py --from-sheet` · `--from-viewer`로 이 파일에 모은다.
