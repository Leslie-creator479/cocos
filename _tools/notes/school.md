# 학교별 시험 범위 목차와 공개 범위

> CLAUDE.md에서 옮겨 온 세부 기록(2026-11-28, 매 대화 불러오는 양을 줄이려고 나눔). 내용은 옮기기 전과 같다. 이 주제로 일할 때 읽고, 새 결정·이력은 이 파일에 더한다.

## `school/2026-2-mid/<학교>-g<학년>/`

학교별 시험 범위 목차(학교: dongkwang, seongnam, seongnam-girls, seongil, pungsaeng). 기말고사는 `school/2026-2-final/<학교>-g<학년>/`(2026-11-04 동광고 2학년부터, 올림포스 기출 2 12~18강 28지문 = 모두 2023~2024 고2 학력평가 기출이라 목차가 모의고사 학습지 `study/<회차>/<번호>/`로 바로 이어진다. 카드 이름 `kc`에 출처 회차를 적음). 자료실 카드는 `add_library.py school "동광고 2학년" school/2026-2-final/dongkwang-g2 28 --group "2026년 2학기 기말고사"`, 중간고사 카드도 grp를 "2026년 2학기 중간고사"로 적어 기말 묶음이 위에 오게 했다. 기말 동의어·반의어는 `syn/2026-2-final-<학교>-g<학년>`(동광고 2학년 28지문은 같은 회차 모의고사 동의어 세트를 reuse_set.py로 그대로 가져와 라벨만 `12강 5번`, 바로가기 `#l12-5`로 바꿈. 자료실 `--group "2026년 2학기 기말고사 · 학교별"`, print-syn.js의 목차 링크도 final을 찾는다). **모의고사 지문만 묶은 학교별 범위는 공개(원장님 결정 2026-11-05)**: 목차의 지문 링크가 모두 모의고사·수능 학습지(`study/<연도>-<월>-g<학년>/…`)이면(EBS 올림포스 기출처럼 강·번호로 묶은 교재 범위라도 모의고사 묶음이면 저작권과 상관없어 공개, 원장님 2026-11-06), 그 목차(school/)와 같은 이름의 syn·game을 모의고사처럼 잠그지 않고 검색에 연다. `_tools/public_school.py`가 school/ 목차를 읽어 `_tools/public_school.json`(공개 이름 목록)을 만들고(seo.py가 돌 때 먼저 부름), lock.mjs가 그 목록을 읽어 잠그지 않는다. 학교별 자료는 교과서와 한 목차에 묶지 않는다(원장님 2026-11-05). 이미 잠긴 페이지가 공개로 바뀌면 `node _tools/lock.mjs status`가 '공개 자료인데 잠긴 쪽'으로 알려 준다: `unlock` → `node _tools/unlock_public.mjs <파일…>`(잠글 때 바뀐 학원생 전용·저작권 안내를 공개 문구로 되돌림) → seo.py. 2026-11-05 처음 적용: 성남여고 2 기말, 중간고사 풍생고 1·성일고 1·성남고 1·2·성남여고 1·2 동의어·반의어 7개를 풀었고, 2026-11-06 동광고 1·2 기말(올림포스 기출 1·2)도 풀었다(잠금 유지: 동광고 1·2 중간, 풍생고 2 중간 — 모의고사가 아닌 지문이 섞임)

## 2026-11-30 성남고 1학년 기말 부교재(올림포스 영어독해 기본 1 15~17강, 11지문)
- 이 교재는 모의고사 묶음이 아닌 EBS 자체 지문이라 잠금·검색 제외. 이미 공개로 올린 성남고 1 기말(2026 10월 고1 모의고사 16지문) 목차·동의어에 섞으면 public_school.py가 그 세트까지 잠그므로, 부교재는 따로 묶었다: 목차 `school/2026-2-final/seongnam-olympos-g1/`(잠그지 않음), 동의어 `syn/2026-2-final-seongnam-olympos-g1`(잠김), 지문 `study/olympos-basic1/<강>-<번호>/`(예제는 `15-ex`, 장문 `17-1-2`). 지문 라벨은 `15강 예제`(수능 대비 ANALYSIS)·`15강 1번`(Practice 01)·`17강 1~2번`(Practice 01-02), 동의어 바로가기 `#l15-ex`·`#l15-1`·`#l17-1-2`.
- 원지문 PDF가 '한 문장 해석' 양식이라 주제·내용 줄이 없어 큰 제목·요지는 새로 만들었다. 원래 문항 유형도 없어 칩에 유형을 쓰지 않았다.

## 2026-12-01 풍생고 1학년 기말 부교재(EBS 단기특강 16~18강, 9지문)
- 범위: 16강 기출예제·2·3번, 17강 기출예제·1·2번, 18강 기출예제·1·2번(16강 1번, 17강 3번 제외). 원지문 HWP는 'Day 16-기출예제' 꼴이고 주제·내용 줄이 없어 큰 제목·요지는 새로 만들었다. 원래 문항 유형도 없어 칩에 유형을 쓰지 않았다.
- 성남고 1 부교재와 같은 방식: 이미 공개로 올린 풍생고 1 기말(2026 10월 고1 모의고사 12지문)과 섞지 않고 따로 묶었다. 목차 `school/2026-2-final/pungsaeng-dangi-g1/`(잠그지 않음), 동의어 `syn/2026-2-final-pungsaeng-dangi-g1`(잠김), 지문 `study/dangi/<강>-<번호>/`(예제 `16-ex`). 지문 라벨 `16강 예제`·`16강 2번`, 동의어 바로가기 `#l16-ex`·`#l16-2`.
- 16강 3번 단어 정리의 house(수용하다)는 공용 발음 파일(assets/say/house.mp3)이 명사 발음이라 `be housed in`으로 넣었다. 문장 녹음에서 `William I`는 build_saudio.py TEXTFIX로 'William the First'로 읽힌다.

## 2026-12-02 풍생고 2학년 기말 부교재(EBS 올림포스 기출 2 13·14·16·17강, 33지문)
- 원장님이 올린 원지문 PDF(한 문장 해석 양식) 기준: 13강 1~10번, 14강 예제·1~10번, 16강 예제·1~5번, 17강 예제·1~5번. 교무실 취합 범위(1~10·1~5번)에 없던 14·16·17강 예제(ANALYSIS)는 파일에 들어 있어 넣었다.
- 모두 2023~2025 고2 학력평가 기출이라 동광고 2 기말처럼 목차가 모의고사 학습지로 바로 이어지고 공개: 목차 `school/2026-2-final/pungsaeng-g2/`, 동의어 `syn/2026-2-final-pungsaeng-g2`(회차 동의어 세트 reuse, 라벨 `14강 예제`·`13강 1번`, 바로가기 `#l14-ex`·`#l13-1`).
- 원지문 머리글 오기 두 곳: 16강 4번은 2025년 3월 '36번'이 아니라 37번, 17강 4번은 2024년 10월 '38번'이 아니라 39번(본문 대조로 확인).

## 2026-12-02 숭신고 2학년 기말(원장님이 학교 공지 그림으로 주심)
- 범위: 교과서(영어Ⅱ NE능률(오선영)) 3과 p.67~73·4과 p.93~99, 올림포스 기출(고2) 3~7강 10~12번·11강 10~12번·12~13강 10~11번·17강 10번, 2026년 10월 고2 21·24·29·30·32·34·39·40번. 시험 구성 객관식 21·주관식 5. 1학년은 원장님이 확인 중.
- 모의고사 8지문: 목차 `school/2026-2-final/sungsin-g2/`, 동의어 `syn/2026-2-final-sungsin-g2`(10월 고2 동의어 세트 재사용, 공개). 1단계 오답에서 막은 것: spend ↔ maintain, high(장애물) ↔ enormous·massive·vast, close to ↔ comparable, typical ↔ different, similar ↔ near, fail to ↔ fall short·flop·work, confirm ↔ agree with·fit·contradict, match ↔ disprove·refute, inclined ↔ glad, happy ↔ willing, weaken ↔ lessen·reduce·decline·drop·fall·increase, diminish ↔ decline·drop·fall·strengthen, traditional ↔ customary, habitual ↔ conventional, buffer ↔ reduce·conceal·hide, decrease ↔ lessen, complex ↔ challenging·hard, difficult ↔ complicated·intricate, specialized ↔ common, distinct ↔ specific·general. 인쇄 DOCX·PDF는 원장님께 보냄.
- 교과서 범위 목차 `school/2026-2-final/sungsin-textbook-g2/`(neo2 3·4과 전체 12지문, 쪽수 범위는 카드 문구에만). 올림포스 기출 고2 10~12번대는 홈페이지 학습지가 없어 범위만 적음.

## 2026-12-02 성남고 2학년 기말 부교재(EBS 수능특강 Light 영어 20~22강, 10지문)
- 범위: 20강 Gateway·1·2·3번(4번 제외), 21강 Gateway·1·2·4번(3번 제외), 22강 2·4번(Gateway·1·3번 제외). 원장님이 올린 파일: 21강은 COCOS 구문분석 PDF(텍스트, Topic·주제·문장별 해석 있음), 22강은 같은 양식의 스캔 PDF(OCR), 20강은 50문항 변형문제집 스캔 PDF(원문만, 해석·주제 없음 → 해석·큰 제목·요지는 새로 씀). 20강 지문 번호는 문제집의 [20-G]·[20-1]~[20-3] 표시로 확인.
- 성남고 1 부교재·풍생고 1 단기특강과 같은 방식: 이미 공개로 올린 성남고 2 기말(2026 10월 고2 모의고사) 목차와 섞지 않고 따로 묶었다. 목차 `school/2026-2-final/seongnam-light-g2/`(잠그지 않음), 동의어 `syn/2026-2-final-seongnam-light-g2`(잠김), 지문 `study/sutlight/<강>-<번호>/`(Gateway는 `20-g`). 라벨 `20강 Gateway`·`20강 1번`, 동의어 바로가기 `#l20-g`·`#l20-1`.
- 21·22강은 원지문 Topic(영어)을 enTitle, 주제(한국어 문장)를 요지(gist)로 썼다(원지문에 괄호 한국어 제목이 없어 큰 제목은 새로 씀). build_saudio.py PRON에 Wohlleben을 더했다.

## 2026-12-02 성일고 2학년 기말 부교재(『구문을 알아야 독해가 된다』 Chapter 7·8·12, 12지문)
- 원장님이 올린 PDF(학원 구문분석 양식, 장마다 Unit 독해 B·Make it Yours·Pattern 문장): 7장 Unit 2 B·Make it Yours 3·5, 8장 Unit 1 B·Unit 3 B·Make it Yours 2·4, 12장 Unit 3 B·Unit 4 B(앞 9문장)·Unit 5 B·Make it Yours 1·4. 한두 문장짜리 Pattern 예문은 학습지로 만들지 않았다.
- 문제로 바뀐 곳은 PDF 분석 쪽의 정답 문장으로 되돌렸다(어법·낱말 정답 반영, 빈칸 채움). 7장 Make it Yours 3은 무관한 문장(②)을 뺐다. 해석은 PDF의 완역, enTitle은 Topic, 요지는 주제 문장. 큰 제목은 새로 씀. 칩의 원래 유형은 PDF 문제 유형.
- 성남고 2 수특 Light와 같은 방식: 목차 `school/2026-2-final/seongil-gualdok-g2/`(잠그지 않음), 동의어 `syn/2026-2-final-seongil-gualdok-g2`(잠김), 지문 `study/gualdok/<장>-u<번호>b/`·`<장>-m<번호>/`. 라벨 `Ch.7 Unit 2 B`·`Ch.7 Make it Yours 3`, 동의어 바로가기 `#l7-u2b`·`#l7-m3`(finish_page.py 사본에 라벨 규칙을 더해 만듦).
- build_saudio.py PRON에 Joshua를 더했다(dʒˈɑːʃjuːə로 읽힘). 단어 발음 failure·turn A against B는 발음 기호로 다시 녹음했다.

## 2026-12-04 숭신고 1학년 기말(원장님이 범위 확인해 주심)
- 범위: 교과서 공통영어2 YBM(김은형) 3·4과, 올림포스 독해의 기본2 11·12·14·15·16강(Practice 지문만), 2026년 10월 고1 22·24·29·30·33·34·39·40번.
- 모의고사 8지문: 목차 `school/2026-2-final/sungsin-g1/`, 동의어 `syn/2026-2-final-sungsin-g1`(10월 고1 동의어 세트 재사용, 공개). 1단계 오답에서 막은 것: shape ↔ change, fundamental ↔ standard, routine ↔ basic, relevant ↔ akin, increase(30번) ↔ aggravate·deepen·intensify(반대 mitigate), ordinary(반대) ↔ particular, worsen(반대) ↔ limit·reduce, little ↔ minutest·smallest(반대 broadest), fine(반대) ↔ extensive, constant ↔ calm·tranquil, necessary(반대) ↔ useless·worthless·trivial, maintain(반대) ↔ destabilize·disturb, equal(반대) ↔ partial, confirm(반대) ↔ deny. 인쇄 DOCX·PDF는 원장님께 보냄.
- 교과서 범위 목차 `school/2026-2-final/sungsin-textbook-g1/`(ce2kim 3과 6·4과 8지문). 올림포스 독해의 기본2는 홈페이지 학습지가 없어 범위만 적음. naesin/sungsin 03 기말 칸에 1·2학년 범위를 채움.
