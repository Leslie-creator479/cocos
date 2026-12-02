"""자료실(library/index.html) '학교별 시험 범위' 칸의 학교·학년 카드 데이터(var SR)를 넣는다 (원장님 결정 2026-12-02).

카드마다 그 시험의 학교 시험 범위를 교과서·부교재·모의고사·기타로 나눠 보여 주고,
홈페이지에 있는 학습지·동의어 링크를 그 줄에 붙인다. 시험 범위도 보고 학습 자료도 바로 쓰게.

  데이터  _tools/school_ranges.json  (시험마다 학교·학년·parts[{k, t, links[[이름, 저장소 경로]]}])
  범위 원문은 교무실 취합 '2학기 기말고사 영어 시험범위'(subs r3__<학교키>__<학년>)·학교별 내신 가이드에서 옮긴다.

  python3 _tools/library_school.py          → 링크 경로가 실제로 있는지 확인하고 자료실에 넣는다
잠금 표시(🔒): textbook/ 과 공개 목록(_tools/public_school.json)·모의고사 이름이 아닌 syn·study 링크.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
LIB = 'library/index.html'
D = json.load(open('_tools/school_ranges.json', encoding='utf8'))
PUB = set(json.load(open('_tools/public_school.json', encoding='utf8')))
MOCK = re.compile(r'^(\d{4}-\d{2}-g\d|suneung-\d{4}-\d{2})$')


def locked(p):
    a, b = p.split('/')[0], p.split('/')[1]
    if a == 'textbook':
        return True
    if a in ('syn', 'game'):
        return not (MOCK.match(b) or b in PUB)
    if a == 'study':
        return not MOCK.match(b)
    if a == 'school':  # 목차는 열리지만 지문이 잠긴 범위
        return p.split('/')[-1] and (p.split('/')[1] + '-' + p.split('/')[2]) not in PUB
    return False


bad, out = [], []
for ex in D['exams']:
    ss = []
    for s in ex['schools']:
        parts = []
        for pt in s['parts']:
            ls = []
            for name, p in pt.get('links', []):
                p = p.strip('/')
                if not os.path.exists(p + '/index.html'):
                    bad.append(p)
                ls.append([name, '../' + p + '/', 1 if locked(p) else 0])
            parts.append({'k': pt['k'], 't': pt['t'], 'l': ls})
        ss.append({'s': s['s'], 'g': s['g'], 'p': parts})
    out.append({'term': ex['term'], 'schools': ss})
if bad:
    sys.exit('없는 경로: ' + ', '.join(bad))

s = open(LIB, encoding='utf8').read()
js = 'var SR = ' + json.dumps(out, ensure_ascii=False) + ';'
if 'var SR = ' in s:
    i = s.index('var SR = ')
    j = s.index(';\n', i) + 1
    s = s[:i] + js + s[j:]
else:
    k = s.index('var D = ')
    j = s.index(';\n', k) + 1
    s = s[:j] + '\n' + js + s[j:]
open(LIB, 'w', encoding='utf8').write(s)
print('자료실 학교별 시험 범위:', ', '.join(f"{e['term']} {len(e['schools'])}개" for e in out))
