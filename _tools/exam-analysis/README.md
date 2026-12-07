# 학교별 내신 분석 스크립트 (school-exam-analysis 스킬에서 옮김, 2026-11-28)

school-exam-analysis 스킬의 부록 A~F를 글자 그대로 옮겨 둔 곳이다. 쓰는 순서와 명령은 스킬 1~6번에 있다.
작업 폴더에 복사해서 쓴다: `cp /home/claude/cocos/_tools/exam-analysis/*.py /home/claude/cocos/_tools/exam-analysis/*.js .`
(exam_images.js는 같은 폴더의 fonts/·logo.txt를 쓰므로 작업 폴더에서 실행한다.)

| 파일 | 스킬 부록 | 하는 일 |
|---|---|---|
| exam_images.js | C | 블로그 이미지 6장(data.json) — 중간고사 틀(모눈종이·빨간 채점 펜) |
| exam_images_final.js | — | 기말고사 틀(2026-12-07 성남고2 기말부터, 선생님 요청: 중간과 다르게). OMR 답안지 콘셉트: 연어색 바탕·왼쪽 타이밍 마크·청록 'FINAL EXAM REVIEW' 띠·검은 마킹 번호·빨간 'FINAL 완전 분석' 도장. 글꼴 fonts/do-hyeon·fonts/gothic-a1(fontsource). data.json은 exam_images.js와 같다. `source.lessons`(과·강별 배점)에는 모의고사 배점도 한 줄 넣는다(원장님 2026-12-07) |
| build_report.py | D | 분석 report.json → COCOS 원지문 틀 .docx |
| build_compare.py | E | 원문 비교 compare.json → 2단 .docx |
| find_changes.py | F | 시험지·원지문 낱말 대조 |
| examples/data.json | A | data.json 예 (성남여고 2학년 2026 2학기 중간) |
| examples/report.json | B | report.json 예 (일부) |

compare.json 예(부록 G)는 학교 시험 문항 원문이 들어 있어 공개 저장소에 두지 않고 스킬에만 있다.

## 부록 A 메모 (원래 문장)
`{{…}}`는 빨간 펜 색. `map`은 5단계 '`map` 쓰는 법'을 따른다(아래 `map`만 동광고 2026 1학년 중간의 실제 값 일부다). 부교재 범위면 `source.lessons_title`을 더 쓴다.
