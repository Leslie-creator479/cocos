// 학교별 내신 분석 블로그 이미지 — 기말고사 판(2026-12-07, 원장님 요청: 중간고사 이미지와 구분되게).
// 같은 data.json으로 6장을 만든다(00 대표 · 01 시험 구성과 출처 · 02 유형별 배점 · 03 출제 지도 · 04 변형 · 05 다음 시험 대비).
// 디자인: OMR 답안지 콘셉트 — 연분홍 답안지 바탕, 왼쪽 타이밍 마크, 칠한 마킹 동그라미 번호, 짙은 청록 띠, 'FINAL' 도장.
// 글꼴: 제목 Do Hyeon, 본문 Gothic A1 (중간고사판 Black Han Sans · IBM Plex · Nanum Pen과 섞지 않는다).
// 사용: NODE_PATH=$(npm root -g) node exam_images_final.js data.json 출력폴더  (fonts/do-hyeon, fonts/gothic-a1, logo.txt 필요)
const fs = require('fs'), path = require('path'); const { chromium } = require('playwright');
const HERE = __dirname, F = HERE + '/fonts';
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), OUT = process.argv[3] || 'img';
const css = ['do-hyeon/400.css', 'gothic-a1/400.css', 'gothic-a1/500.css', 'gothic-a1/600.css', 'gothic-a1/700.css', 'gothic-a1/800.css']
  .map(p => `<link rel="stylesheet" href="file://${F}/${p}">`).join('');
const logo = fs.readFileSync(HERE + '/logo.txt', 'utf8').trim();
const C = { ink: '#1E2328', navy: '#0E4A4C', navy2: '#4E8C87', red: '#E2552F', paper: '#FFF6F1', omr: '#F3C9BB', muted: '#6B6560', line: '#EBCFC4', grey: '#C9BDB6' };
const HEAD = "'Do Hyeon',sans-serif", BODY = "'Gothic A1',sans-serif";
const R = s => String(s).replace(/\{\{(.+?)\}\}/g, `<span style="color:${C.red}">$1</span>`);
const page = inner => `<!doctype html><html lang="ko"><head><meta charset="utf-8">${css}<style>
body{margin:0;word-break:keep-all;font-family:${BODY};color:${C.ink}}
.h{font-family:${HEAD};font-weight:400;letter-spacing:-0.01em}
.paper{position:relative;background-color:${C.paper};background-image:radial-gradient(circle at 12px 12px, rgba(226,85,47,.10) 6.5px, transparent 7.5px);background-size:44px 30px}
.paper::before{content:'';position:absolute;left:0;top:0;bottom:0;width:22px;background:repeating-linear-gradient(to bottom, ${C.ink} 0 10px, transparent 10px 34px);opacity:.85}
.bub{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;border:2.5px solid ${C.red};color:${C.red};font-family:${HEAD}}
.bub.on{background:${C.ink};border-color:${C.ink};color:#fff}
</style></head><body>${inner}</body></html>`;

function thumb(t) {
  const bubs = ['1','2','3','4','5'].map((b, i) => `<span class="bub${i === 3 ? ' on' : ''}" style="width:50px;height:50px;font-size:28px">${b}</span>`).join('');
  const stats = t.stats.map(([a, b]) => `<div style="flex:1;background:#fff;border:2.5px solid ${C.navy};border-radius:14px;padding:16px 10px;display:flex;flex-direction:column;align-items:center;gap:2px"><span class="h" style="font-size:50px;color:${C.navy};line-height:1">${a}</span><span style="font-size:20px;font-weight:700;color:${C.muted}">${b}</span></div>`).join('');
  return page(`<div id="c" class="paper" style="width:960px;height:960px;box-sizing:border-box;padding:0 64px 0 86px;overflow:hidden;display:flex;flex-direction:column">
  <div style="margin:0 -64px 0 -86px;background:${C.navy};color:#fff;padding:22px 64px 22px 86px;display:flex;justify-content:space-between;align-items:center">
    <span class="h" style="font-size:30px;letter-spacing:.16em">FINAL EXAM REVIEW</span><span style="font-size:20px;font-weight:700;opacity:.9">${t.report_no}</span></div>
  <div style="margin-top:34px;display:flex;align-items:center;gap:14px;font-size:22px;font-weight:700;color:${C.muted}"><span>${t.exam}</span><span style="flex:1;border-top:2px dashed ${C.line}"></span>${bubs}</div>
  <div style="margin-top:48px;position:relative">
    <div class="h" style="font-size:138px;line-height:1.02;color:${C.ink}">${t.line1}</div>
    <div class="h" style="font-size:138px;line-height:1.02;margin-top:6px"><span style="background:linear-gradient(transparent 58%, ${C.omr} 58%)">${t.circled} ${t.line2}</span></div>
    <div class="h" style="font-size:96px;line-height:1.1;margin-top:14px;color:${C.navy}">영어 ${t.underlined}</div>
    <div style="position:absolute;right:-10px;top:262px;width:190px;height:190px;border:7px solid ${C.red};border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-14deg);color:${C.red};opacity:.92;box-shadow:inset 0 0 0 5px ${C.paper}, inset 0 0 0 8px ${C.red}">
      <span class="h" style="font-size:44px;line-height:1">FINAL</span><span style="font-size:22px;font-weight:800;margin-top:6px">${t.pen_note}</span></div>
  </div>
  <div style="margin-top:44px;font-size:28px;font-weight:700;color:${C.muted}">${t.sub}</div>
  <div style="margin-top:26px;display:flex;gap:14px">${stats}</div>
  <div style="margin-top:auto;margin-left:-86px;margin-right:-64px;background:${C.ink};color:#fff;padding:22px 64px 22px 86px;display:flex;justify-content:space-between;align-items:center">
    <span style="background:#fff;border-radius:10px;padding:9px 14px;display:inline-flex"><img src="${logo}" style="width:150px;height:33px;object-fit:contain"></span>
    <span style="font-size:21px;font-weight:700">${t.footer}</span></div>
</div>`);
}
function card(no, kicker, title, body) {
  return page(`<div id="c" class="paper" style="width:960px;box-sizing:border-box;padding:0 56px 34px 78px;display:flex;flex-direction:column;gap:24px">
 <div style="margin:0 -56px 0 -78px;background:${C.navy};color:#fff;padding:18px 56px 18px 78px;display:flex;justify-content:space-between;align-items:center">
  <span class="h" style="font-size:22px;letter-spacing:.18em">FINAL EXAM REVIEW</span><span style="font-size:17px;font-weight:700">${D.header_right}</span></div>
 <div style="display:flex;gap:20px;align-items:center;margin-top:6px">
  <span class="bub on" style="flex:none;width:78px;height:78px;font-size:36px">${no}</span>
  <div style="display:flex;flex-direction:column;gap:4px"><span style="font-size:19px;font-weight:800;color:${C.red};letter-spacing:.06em">${kicker}</span>
   <div class="h" style="font-size:46px;line-height:1.22">${R(title)}</div></div></div>
 ${body}
 <div style="display:flex;justify-content:space-between;align-items:center;border-top:2px dashed ${C.line};padding-top:14px;font-size:15px;color:${C.muted}">
  <img src="${logo}" style="width:110px;height:24px;object-fit:contain;object-position:left center"><span>코코스학원 분석 자료 · 무단 복제·배포 금지 · cocosedu.kr</span></div>
</div>`);
}
const box = (inner, extra = '') => `<div style="background:#fff;border:2px solid ${C.navy};border-radius:16px;padding:26px 28px;${extra}">${inner}</div>`;
const h3 = t => `<div style="font-size:23px;font-weight:700;margin-bottom:16px;padding-bottom:10px;border-bottom:2px solid ${C.line}">${t}</div>`;
const note = t => `<div style="margin-top:14px;font-size:19px;color:${C.muted}">${t}</div>`;

function img1(s) {   // 시험 구성 · 출처
  const tiles = s.tiles.map(([a, b, c], i, all) => { const last = i === all.length - 1;
    return `<div style="flex:1;background:${last ? C.navy : '#fff'};color:${last ? '#fff' : C.ink};border:2px solid ${C.navy};border-radius:16px;padding:20px 24px">
     <div style="font-size:19px;font-weight:600;opacity:.8">${a}</div><div class="h" style="font-size:46px;margin-top:4px">${b}</div><div style="font-size:20px;font-weight:600">${c}</div></div>`; }).join('');
  const COL = [C.navy, C.navy2, C.red, '#8A6D3B', '#2E7D6B'];
  const src = s.sources.map((r, i) => [...r, r[2] > 0 ? COL[i % COL.length] : C.grey]);
  const total = src.reduce((a, r) => a + r[2], 0);
  const bar = src.filter(r => r[2] > 0).map(([n, k, p, col]) => `<div style="width:${p / total * 100}%;background:${col};color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:700;white-space:nowrap">${p / total >= .07 ? p + '점' : ''}</div>`).join('');
  const rows = src.map(([n, k, p, col]) => `<div style="display:flex;align-items:center;gap:14px;font-size:21px;padding:9px 0;border-bottom:1px solid ${C.line}">
     <span style="width:18px;height:18px;background:${col}"></span><span style="flex:1;font-weight:600">${n}</span><span style="width:110px;text-align:right;color:${C.muted}">${k}문항</span><span style="width:110px;text-align:right;font-weight:700">${p}점</span></div>`).join('');
  const mx = Math.max(...s.lessons.map(r => r[1]));
  const les = s.lessons.map(([n, p]) => `<div style="display:flex;align-items:center;gap:14px;font-size:20px;margin:8px 0">
     <span style="width:200px;font-weight:600">${n}</span><span style="height:24px;width:${p / mx * 440}px;background:${p === mx ? C.red : C.grey}"></span><span style="font-weight:700">${(+p).toFixed(1)}점</span></div>`).join('');
  return card('01', '시험 구성과 출처', s.title, `<div style="display:flex;gap:16px">${tiles}</div>` +
    box(h3('출처별 배점 (100점 기준)') + `<div style="display:flex;height:60px;border:2px solid ${C.ink}">${bar}</div><div style="margin-top:12px">${rows}</div>${note(s.note)}`) +
    (s.lessons.length ? box(h3(s.lessons_title || '교과서 과별 배점') + les) : ''));
}
function img2(s) {   // 유형별 배점
  const max = Math.max(...s.mc.map(r => r[2]), ...s.sv.map(r => r[2]));
  const row = (n, k, p, col) => `<div style="display:flex;align-items:center;gap:16px;margin:11px 0;font-size:20px">
     <span style="flex:none;width:330px;text-align:right;font-weight:600;white-space:nowrap">${n}</span><span style="flex:none;height:30px;width:${p / max * 240}px;background:${col}"></span>
     <span style="font-weight:700;white-space:nowrap">${(+p).toFixed(1)}점 <span style="font-weight:500;color:${C.muted}">(${k}문항)</span></span></div>`;
  return card('02', '문제 유형별 배점', s.title,
    box(h3(s.mc_title) + s.mc.map(([n, k, p, h]) => row(n, k, p, h ? C.red : C.grey)).join('') + note(s.mc_note)) +
    box(h3(s.sv_title) + s.sv.map(([n, k, p]) => row(n, k, p, C.navy)).join('') + note(s.sv_note)));
}
function img4(s, no = '04') {   // 변형 분석
  const COL = [C.red, C.navy, C.navy2];
  const prog = ([n, a, b], i) => `<div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:21px;font-weight:700"><span>${n}</span><span>${a} / ${b}지문</span></div>
    <div style="height:22px;border:2px solid ${C.ink};margin-top:10px;background:#fff"><div style="height:100%;width:${a / b * 100}%;background:${COL[i]}"></div></div>
    <div class="h" style="font-size:30px;color:${COL[i]};margin-top:8px">${Math.round(a / b * 100)}% 변형</div></div>`;
  const rows = s.techniques.map(([a, b], i) => `<div style="display:flex;gap:14px;align-items:baseline;padding:12px 0;border-bottom:1px solid ${C.line};font-size:20px">
    <span class="h" style="color:${C.red};width:30px;font-size:24px">${i + 1}</span><span style="flex:1;font-weight:600">${a}</span><span style="color:${C.muted};text-align:right">${b}</span></div>`).join('');
  return card(no, '지문 · 어휘 변형', s.title, box(`<div style="display:flex;gap:40px">${s.progress.map(prog).join('')}</div>${note(s.note)}`) + box(h3(`변형 방식 ${s.techniques.length}가지`) + rows));
}
function img5(s, no = '05') {   // 대비 체크리스트
  const cards = s.points.map(([a, b]) => `<div style="background:#fff;border:2px solid ${C.navy};border-radius:16px;padding:22px 24px;display:flex;flex-direction:column;gap:10px">
    <div style="display:flex;align-items:center;gap:12px"><span class="bub on" style="flex:none;width:34px;height:34px;font-size:18px">✓</span><span class="h" style="font-size:26px">${a}</span></div>
    <div style="font-size:19px;line-height:1.6;color:${C.muted}">${b}</div></div>`).join('');
  return card(no, s.kicker || '다음 시험 대비 체크리스트', s.title, `<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">${cards}</div>`);
}

function imgMap(s, no) {   // 시험 범위 지문 출제 지도 (원래 유형 정보 없이 출처 대조만으로 만든다)
  const ST = { keep: [C.navy, '#fff', C.ink, ''], change: [C.red, '#FDEDEA', C.ink, '변형'], none: [C.grey, 'transparent', C.grey, ''] };
  const cell = ([code, ex, topic, st]) => { const [bd, bg, fg, tag] = ST[st];
    return `<div style="flex:1 1 0;min-width:0;display:flex"><div style="flex:1;min-width:0;border:2px ${st === 'none' ? 'dashed' : 'solid'} ${bd};background:${bg};padding:10px 12px;display:flex;flex-direction:column;gap:4px">
      <div style="display:flex;justify-content:space-between;align-items:baseline;white-space:nowrap"><span style="font-size:15px;font-weight:600;color:${C.muted}">${code}</span>${tag ? `<span style="font-size:14px;font-weight:700;color:#fff;background:${C.red};padding:1px 7px">${tag}</span>` : ''}</div>
      <div class="h" style="font-size:${st === 'none' ? 22 : 27}px;color:${st === 'none' ? C.grey : (st === 'change' ? C.red : C.navy)};white-space:nowrap">${st === 'none' ? '미출제' : ex}</div>
      <div style="font-size:15px;line-height:1.35;color:${fg};overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${topic}</div></div></div>`; };
  const n = Math.max(...s.rows.map(r => r[1].length));
  const rows = s.rows.map(([head, cells]) => `<div style="display:flex;align-items:stretch;gap:10px;margin:9px 0">
     <div style="flex:none;width:92px;display:flex;align-items:center;font-size:20px;font-weight:700">${head}</div>
     ${cells.map(cell).join('')}${'<div style="flex:1 1 0"></div>'.repeat(n - cells.length)}</div>`).join('');
  const key = (bd, bg, dash, t) => `<span style="display:inline-flex;align-items:center;gap:8px;margin-right:22px"><span style="width:22px;height:16px;border:2px ${dash ? 'dashed' : 'solid'} ${bd};background:${bg}"></span>${t}</span>`;
  return card(no, s.kicker || '시험 범위 지문 출제 지도', s.title,
    box(rows + `<div style="margin-top:16px;font-size:17px;color:${C.muted}">${key(C.navy, '#fff', 0, '본문 그대로 출제')}${key(C.red, '#FDEDEA', 0, '본문 변형 출제')}${key(C.grey, 'transparent', 1, '미출제')}</div>`) +
    (s.callout ? `<div style="border-left:8px solid ${C.red};border-radius:12px;background:#fff;padding:20px 24px;font-size:21px;line-height:1.7">${s.callout}</div>` : ''));
}

// 03 = 시험 범위 지문 출제 지도(map). data.json에 map이 없으면 빼고 뒤 두 장을 03·04로 당긴다.
const seq = [['문제유형별_배점', n => img2(D.types)]];
if (D.map) seq.push(['지문_출제지도', n => imgMap(D.map, n)]);
seq.push(['지문변형_분석', n => img4(D.variation, n)], ['다음시험_대비', n => img5(D.final, n)]);
const items = [['00_대표이미지', thumb(D.thumb)], ['01_시험구성_출처비율', img1(D.source)],
  ...seq.map(([name, f], i) => { const no = String(i + 2).padStart(2, '0'); return [no + '_' + name, f(no)]; })];
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch(), p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 960, height: 960 } });
  for (const [name, html] of items) {
    const tmp = path.join(OUT, '_t.html'); fs.writeFileSync(tmp, html);
    await p.goto('file://' + path.resolve(tmp)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
    const fams = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family));
    if (!fams.some(f => /Do Hyeon/.test(f)) || !fams.some(f => /Gothic A1/.test(f))) console.log('경고: 글꼴이 안 불러와짐', name);
    const file = path.join(OUT, D.file_prefix + name + '.png');
    await (await p.$('#c')).screenshot({ path: file }); fs.unlinkSync(tmp); console.log(file);
  }
  await b.close();
})();
