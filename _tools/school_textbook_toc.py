"""학교 시험 범위 중 교과서 부분만 그 학교용 목차로 따로 묶는다 (원장님 결정 2026-12-02).
모의고사·부교재 범위처럼 school/<시험>/<학교>-textbook-g<학년>/ 에 목차를 만들고, 지문은 기존 교과서 학습지(textbook/<교재>/<과>/<번호>/, 잠김)로 잇는다.
목차 자체는 잠그지 않는다(교과서 지문이라 검색 제외는 seo.py가 붙임). 동의어·반의어는 교과서 과별 페이지(syn/<교재>-<과>)를 그대로 쓴다.

  COCOS_LOCK_PW=… python3 _tools/school_textbook_toc.py <시험 폴더 예 2026-2-final> <학교키> <학년> "<교과서 이름>" <교재/과> [<교재/과> …]
  예) … 2026-2-final seongnam 1 "공통영어2 NE능률(민병천) 3·4과" ce2min/3 ce2min/4
틀은 school/2026-2-final/seongnam-olympos-g1(부교재 목차). 과 목차는 잠겨 있어 임시 폴더에 복사해 풀어서 읽는다.
"""
import json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
NAME = {'dongkwang': '동광고', 'seongnam': '성남고', 'seongnam-girls': '성남여고', 'seongil': '성일고', 'pungsaeng': '풍생고', 'sungsin': '숭신고'}
term, sch, g, book, lessons = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
tdir = tempfile.mkdtemp()
items = []
for L in lessons:
    src = f'textbook/{L}/index.html'; dst = os.path.join(tdir, L.replace('/', '_') + '.html')
    shutil.copy(src, dst)
    t = open(dst, encoding='utf8').read()
    if 'var TOC' not in t:
        subprocess.run(['node', '_tools/lock.mjs', 'unlock', dst], check=True, capture_output=True)
        t = open(dst, encoding='utf8').read()
    m = re.search(r'var TOC\s*=\s*', t); D, _ = json.JSONDecoder().raw_decode(t[m.end():])
    for it in D['items']:
        it = dict(it); it['u'] = '../../../textbook/' + L + '/' + it['u']
        items.append(it)
shutil.rmtree(tdir)
tpl = open('school/2026-2-final/seongnam-olympos-g1/index.html', encoding='utf8').read()
m = re.search(r'var TOC\s*=\s*', tpl); _, e = json.JSONDecoder().raw_decode(tpl[m.end():])
kt = {'mid': '중간고사', 'final': '기말고사'}[term.split('-')[-1]]
sn = f'{NAME[sch]} {g}학년 2학기 {kt}'
TOC = {'chips': [sn, '교과서 · ' + book, f'{len(items)}개 지문'],
       'h1': f'{sn} 교과서 온라인 학습지',
       'gist': f'{sn} 시험 범위 가운데 교과서 {book} 본문을 한곳에 모았어요. 지문을 눌러 들어가면 해석, 문장 듣기, 단어, 마인드맵, 확인 퀴즈, 문장 배열까지 공부할 수 있어요(학원생 비밀번호로 열려요). 같은 시험 범위의 모의고사·부교재 지문은 자료실 학교별 시험 범위에 따로 있어요.',
       'footer': '지문 출처: ' + book + ' 교과서 본문', 'items': items}
s = tpl[:m.end()] + json.dumps(TOC, ensure_ascii=False)[:-1] + '\n}' + tpl[m.end() + e:]
s = re.sub(r'<title>.*?</title>', f'<title>[코코스학원] {sn} 교과서({book}) 온라인 학습지 목차</title>', s, count=1)
out = f'school/{term}/{sch}-textbook-g{g}/index.html'
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf8').write(s)
print(out, len(items), '지문')
