#!/usr/bin/env python3
"""공개 학습지의 문장 녹음(s1.mp3 …)을 두 번째 저장소 cocos-audio로 옮긴다 (원장님 결정 2026-12-24).

홈페이지(GitHub Pages) 1GB 한도 때문에 문장 녹음만 따로 둔다. 단어 발음(assets/say)은 옮기지 않는다.
학습지의 SAUDIO 목록 "s1.mp3"을 "https://leslie-creator479.github.io/cocos-audio/<학습지 경로>/s1.mp3"로 바꾸고,
녹음 파일은 cocos-audio 저장소의 같은 경로에 둔 뒤 홈페이지 폴더에서 지운다.

준비: cocos-audio 저장소를 이 저장소 옆(../cocos-audio)에 받아 둔다(add_repo access push → git clone --depth 1).
순서(녹음을 먼저 올려야 소리가 끊기지 않는다):
  1) seo.py까지 돌린 뒤      python3 _tools/audio_move.py copy  [study/<회차> …]   # 복사만. 이어서 cocos-audio를 커밋·푸시
  2) cocos-audio 배포 확인 뒤  python3 _tools/audio_move.py switch [study/<회차> …]   # 주소를 바꾸고 원래 파일을 지움
  3) 홈페이지를 커밋·푸시
  python3 _tools/audio_move.py check   # 아직 홈페이지에 남은 녹음 수, 주소와 파일이 맞는지 검사
옵션: switch --keep  주소만 바꾸고 원래 파일은 남긴다.
switch는 cocos-audio의 origin/main에 똑같은 파일이 올라가 있을 때만 바꾼다. 여러 번 돌려도 같다.
"""
import hashlib, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.environ.get('COCOS_AUDIO', os.path.join(os.path.dirname(ROOT), 'cocos-audio'))
BASE = 'https://leslie-creator479.github.io/cocos-audio/'
S_BLOCK = re.compile(r'(/\* ==== SAUDIO:START ==== \*/)([\s\S]*?)(/\* ==== SAUDIO:END ==== \*/)')
LOCAL = re.compile(r'"(s\d+\.mp3)"')
REMOTE = re.compile(r'"' + re.escape(BASE) + r'([^"]+\.mp3)"')


def pages(args):
    tops = [os.path.join(ROOT, a.strip('/')) for a in args] or [os.path.join(ROOT, 'study')]
    for top in tops:
        for d, _, fs in os.walk(top):
            if 'index.html' in fs:
                t = open(os.path.join(d, 'index.html'), encoding='utf-8').read()
                m = S_BLOCK.search(t)
                if m and 'id="cocos-lock"' not in t:
                    yield d, os.path.relpath(d, ROOT).replace(os.sep, '/'), t, m


def blob(p):  # git blob 해시
    b = open(p, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def pushed():
    subprocess.run(['git', '-C', AUD, 'fetch', '-q', 'origin', 'main'], check=True)
    o = subprocess.run(['git', '-C', AUD, 'ls-tree', '-r', '-z', 'origin/main'], capture_output=True, text=True, check=True).stdout
    return {l.split('\t', 1)[1]: l.split()[2] for l in o.split('\0') if l}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    keep = '--keep' in sys.argv
    if not a or a[0] not in ('copy', 'switch', 'check'):
        sys.exit(__doc__)
    mode, args = a[0], a[1:]
    if not os.path.isdir(os.path.join(AUD, '.git')):
        sys.exit(f'cocos-audio 저장소가 없습니다: {AUD} (add_repo access push 뒤 git clone)')
    if mode == 'copy':
        n = p = 0
        for d, rel, t, m in pages(args):
            fs = LOCAL.findall(m.group(2))
            for f in fs:
                os.makedirs(os.path.join(AUD, rel), exist_ok=True)
                shutil.copyfile(os.path.join(d, f), os.path.join(AUD, rel, f)); n += 1
            p += bool(fs)
        print(f'복사: 학습지 {p}개 · 녹음 {n}개 → {AUD} (이제 그 저장소를 커밋·푸시)')
        return
    remote = pushed()
    if mode == 'switch':
        n = p = 0; bad = []
        for d, rel, t, m in pages(args):
            fs = LOCAL.findall(m.group(2))
            if not fs:
                continue
            miss = [f for f in fs if remote.get(f'{rel}/{f}') != blob(os.path.join(d, f))]
            if miss:
                bad.append(f'{rel} {miss[0]}'); continue
            t2 = t[:m.start(2)] + LOCAL.sub(lambda x: f'"{BASE}{rel}/{x.group(1)}"', m.group(2)) + t[m.end(2):]
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(t2)
            if not keep:
                for f in fs:
                    os.remove(os.path.join(d, f))
            n += len(fs); p += 1
        print(f'주소 바꿈: 학습지 {p}개 · 녹음 {n}개' + (' (원래 파일은 남김)' if keep else ' · 원래 파일 지움'))
        if bad:
            sys.exit(f'새 저장소에 올라가지 않아 건너뜀 {len(bad)}개: ' + ', '.join(bad[:5]))
        return
    loc = rem = 0; bad = []; left = 0
    for d, rel, t, m in pages(args):
        loc += len(LOCAL.findall(m.group(2)))
        bad += [f'{rel}/{f}' for f in LOCAL.findall(m.group(2)) if not os.path.exists(os.path.join(d, f))]
        for f in REMOTE.findall(m.group(2)):
            rem += 1
            if f not in remote or os.path.dirname(f) != rel:
                bad.append(f)
        if REMOTE.search(m.group(2)):
            left += sum(1 for f in os.listdir(d) if re.fullmatch(r's\d+\.mp3', f))
    print(f'홈페이지에 남은 문장 녹음 {loc}개 · cocos-audio 주소 {rem}개 · 주소를 바꿨는데 남은 원래 파일 {left}개 · 없는 녹음 {len(bad)}개')
    if bad:
        sys.exit('없는 녹음: ' + ', '.join(bad[:5]))


main()
