/* 코코스 동의어·반의어 'PDF로 저장' (모든 동의어·반의어 페이지가 함께 쓰는 파일)
   - 머리에 '이 지문 PDF' · '전체 지문 PDF' 버튼을 넣는다.
   - 누르면 DATA.passages로 인쇄용 화면(원지문 ★◆ 표시·해석·어휘 정리·2단계 문맥 속 고르기·
     3단계 어휘 추론 변형·정답)을 만들고 인쇄 창을 연다. PDF는 학생 기기에서 만들어진다.
   이 파일 하나를 고치면 모든 동의어·반의어 페이지의 PDF 모양이 함께 바뀐다. */
/* 밑줄이 g·p·q·y 같은 글자 아래에서 끊기지 않게(2026-10-25 원장님 요청): 화면·PDF 모두 */
(function () {
  try {
    if (document.getElementById('cocos-ul-fix')) return;
    var s = document.createElement('style'); s.id = 'cocos-ul-fix';
    s.textContent = 'u,ins,.u,[style*="underline"]{text-decoration-skip-ink:none;-webkit-text-decoration-skip:none;text-decoration-skip:none}';
    (document.head || document.documentElement).appendChild(s);
  } catch (e) {}
})();

(function () {
  'use strict';
  var D = window.DATA;
  if (!D || !D.passages || window.__cocosPrintSyn) return;
  window.__cocosPrintSyn = true;

  var NUM = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function num(n) { return '<span class="cp-num">' + n + '</span>'; }
  function rnd(seed) { var s = seed * 9301 + 49297; return function () { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }
  function mk(w) { return (w.star ? '<b class="cp-s">★</b>' : '') + (w.topic ? '<b class="cp-t">◆</b>' : ''); }
  function lines(p, fn) {
    return (p.lines || []).map(function (segs) {
      if (segs.length === 1 && segs[0] === '↓') return '<p class="cp-arrow">↓</p>';
      return '<p>' + segs.map(function (s) { return typeof s === 'number' ? fn(s) : esc(s); }).join('') + '</p>';
    }).join('');
  }

  var CSS = [
    '#cocos-pdf-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:14px}',
    '.cocos-pdf-btn{display:inline-flex;align-items:center;gap:7px;font:inherit;font-size:15px;font-weight:700;padding:9px 16px;border-radius:999px;border:1.5px solid var(--accent,#0A7FBF);background:var(--card,#fff);color:var(--accent-ink,#065A88);cursor:pointer}',
    '.cocos-pdf-btn:hover{background:var(--accent-soft,#E2F3FC)}',
    '.cocos-pdf-btn svg{width:18px;height:18px}',
    '#cocos-pdf-row small{font-size:13px;color:var(--muted,#5B6278);flex-basis:100%}',
    '#cocos-pdf-tip{flex-basis:100%;font-size:13.5px;color:var(--ink,#1B2033);background:var(--accent-soft,#E2F3FC);border-radius:10px;padding:10px 14px;margin:0}#cocos-pdf-tip .cocos-ext{display:inline-block;margin-top:8px;padding:7px 14px;border-radius:999px;background:var(--accent,#0A7FBF);color:#fff;font-weight:700;text-decoration:none}',
    '@media screen{#cocos-print{display:none}}',
    '@media print{',
    /* 좌우 여백은 내용 안쪽 여백으로 준다: 인쇄 창에서 '여백 없음'을 골라도 좌우가 꽉 차지 않게 (2026-10-15) */
    '  @page{size:A4;margin:12mm 0 13mm}',
    '  html,body{width:auto!important;min-width:0!important;max-width:none!important;overflow:visible!important}',
    '  #cocos-print{padding:0 14mm!important;box-sizing:border-box;width:auto!important;max-width:100%!important}',
    '  html,body{background:#fff!important;color:#1B2033!important;margin:0!important;padding:0!important}',
    '  body>*:not(#cocos-print){display:none!important}',
    '  #cocos-print{display:block!important}',
    '}',
    '#cocos-print{--p-ink:#1B2033;--p-muted:#5B6278;--p-line:#D5D9E3;--p-acc:#0A7FBF;--p-acc-ink:#065A88;--p-soft:#E9F5FC;--p-red:#B3261E;--p-topic:#C25A12;',
    '  color:var(--p-ink);font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:10.5pt;line-height:1.65;word-break:keep-all;overflow-wrap:break-word;',
    '  -webkit-print-color-adjust:exact;print-color-adjust:exact}',
    '#cocos-print *{box-sizing:border-box}',
    '#cocos-print p{margin:0}',
    '#cocos-print h1,#cocos-print h2,#cocos-print h3{color:var(--p-ink);font-family:"Noto Sans KR","Apple SD Gothic Neo",sans-serif;letter-spacing:0}',
    '#cocos-print .cp-en{font-family:"Source Serif 4",Georgia,"Times New Roman",serif}',
    '#cocos-print .cp-num{font-size:.72em;font-weight:400;line-height:1;vertical-align:.08em}',
    '#cocos-print .cp-top{display:flex;justify-content:space-between;align-items:center;border-bottom:2.5px solid var(--p-acc);padding-bottom:6px;margin-bottom:10px}',
    '#cocos-print .cp-top .logo{display:inline-block;width:118px;height:27px}',
    '#cocos-print .cp-top span{font-size:9pt;color:var(--p-muted)}',
    '#cocos-print .cp-chips{font-size:9pt;color:var(--p-acc-ink);font-weight:700}',
    '#cocos-print .cp-ph{break-inside:avoid;margin:2px 0 6px}',
    '#cocos-print .cp-ph h1{font-size:15.5pt;line-height:1.35;margin:2px 0}',
    '#cocos-print .cp-ph .cp-ent{font-family:"Source Serif 4",Georgia,serif;font-style:italic;color:var(--p-muted);font-size:10.5pt}',
    '#cocos-print .cp-sum{border:1px solid var(--p-line);border-left:4px solid var(--p-acc);border-radius:6px;padding:6px 10px;font-size:9.8pt;margin-top:6px}',
    '#cocos-print h2{display:flex;align-items:center;gap:8px;font-size:12pt;margin:14px 0 6px;padding-bottom:3px;border-bottom:1px solid var(--p-line);break-after:avoid;page-break-after:avoid}',
    '#cocos-print h2 small{font-weight:400;font-size:8.8pt;color:var(--p-muted);margin-left:auto}',
    '#cocos-print .cp-newpage{break-before:page;page-break-before:always}',
    '#cocos-print .cp-keys{font-size:8.8pt;color:var(--p-muted);margin:0 0 4px}',
    '#cocos-print .cp-keys span{margin-right:12px}',
    '#cocos-print .cp-s{color:var(--p-red);font-weight:700;font-size:.8em}',
    '#cocos-print .cp-t{color:var(--p-topic);font-weight:700;font-size:.8em}',
    '#cocos-print .cp-text{font-family:"Source Serif 4",Georgia,serif;font-size:11pt;line-height:1.95;border:1px solid var(--p-line);border-radius:6px;padding:8px 12px}',
    '#cocos-print .cp-text p{margin:0 0 4px}',
    '#cocos-print .cp-text .cp-arrow{text-align:center;margin:2px 0}',
    '#cocos-print .cp-w{color:var(--p-acc-ink);font-weight:600}',
    '#cocos-print .cp-w.cp-ws{color:var(--p-red)}',
    '#cocos-print .cp-w.cp-wt{text-decoration:underline;text-decoration-color:var(--p-topic);text-decoration-thickness:1.5px;text-underline-offset:3px}',
    '#cocos-print .cp-text sup,#cocos-print .cp-ko sup{font-family:"Noto Sans KR",sans-serif;font-size:6.8pt;font-weight:700;color:var(--p-acc);margin-left:1px}',
    '#cocos-print .cp-foot{font-size:8.8pt;color:var(--p-muted);margin-top:3px}',
    '#cocos-print .cp-ko{font-size:10pt;line-height:1.85;background:#F6F8FB;border-radius:6px;padding:7px 11px;margin-top:6px}',
    '#cocos-print .cp-ko b{color:var(--p-acc-ink)}',
    '#cocos-print table.cp-vt{width:100%;border-collapse:collapse;font-size:9.3pt}',
    '#cocos-print .cp-vt th{background:var(--p-soft);color:var(--p-acc-ink);font-weight:700;padding:4px 6px;border:1px solid var(--p-line);text-align:left}',
    '#cocos-print .cp-vt td{padding:3px 6px;border:1px solid var(--p-line);vertical-align:top}',
    '#cocos-print .cp-vt tr{break-inside:avoid}',
    '#cocos-print .cp-keep{break-inside:avoid;page-break-inside:avoid}',
    '#cocos-print .cp-vt tr.cp-both td{background:#FFF6EE}',
    '#cocos-print .cp-vt td.cp-no{white-space:nowrap;color:var(--p-muted)}',
    '#cocos-print .cp-vt td.cp-h{font-family:"Source Serif 4",Georgia,serif;font-weight:600;font-size:10.2pt}',
    '#cocos-print .cp-vt td.cp-l{font-family:"Source Serif 4",Georgia,serif;font-size:9.8pt}',
    '#cocos-print .cp-stem{font-weight:700;margin:2px 0 4px}',
    '#cocos-print .cp-pk{white-space:nowrap;font-family:"Noto Sans KR",sans-serif;font-size:8.8pt;border:1px solid var(--p-line);border-radius:4px;padding:0 4px;margin:0 1px}',
    '#cocos-print .cp-pk i{font-style:normal;font-family:"Source Serif 4",Georgia,serif;font-size:10.2pt}',
    '#cocos-print .cp-pk em{font-style:normal;color:var(--p-muted);margin:0 3px}',
    '#cocos-print .cp-set{break-inside:avoid;margin:0 0 10px}',
    '#cocos-print .cp-set .cp-text{font-size:10.4pt;line-height:1.85}',
    '#cocos-print .cp-ul{text-decoration:underline;text-underline-offset:3px}',
    '#cocos-print .cp-opts{display:flex;gap:22px;margin:4px 0 0 4px;font-size:11pt}',
    '#cocos-print .cp-ans{font-size:9.4pt}',
    '#cocos-print .cp-ans .cp-row{display:grid;grid-template-columns:52px 1fr;gap:4px;padding:3px 0;border-bottom:1px dashed var(--p-line);break-inside:avoid}',
    '#cocos-print .cp-ans .cp-row>b:first-child{color:var(--p-acc);white-space:nowrap}',
    '#cocos-print .cp-ans i{font-family:"Source Serif 4",Georgia,serif}',
    '#cocos-print .cp-lab{display:inline-block;font-size:8.5pt;font-weight:700;color:var(--p-acc-ink);background:var(--p-soft);border-radius:4px;padding:1px 7px;margin:8px 0 3px}',
    '#cocos-print .cp-pgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:1px solid var(--p-line);border-radius:6px;overflow:hidden}',
    '#cocos-print .cp-pgrid div{padding:3px 7px;border-right:1px solid var(--p-line);border-bottom:1px solid var(--p-line);font-size:9.4pt}',
    '#cocos-print .cp-pgrid div b{color:var(--p-acc);margin-right:5px}',
    '#cocos-print .cp-end{margin-top:16px;padding-top:7px;border-top:2px solid var(--p-acc);font-size:8.5pt;color:var(--p-muted);break-inside:avoid}',
    '#cocos-print .cp-end p{margin:2px 0}',
    '#cocos-print .cp-end b{color:var(--p-ink)}'
  ].join('\n');

  function passage(p, k, first) {
    var h = [], W = p.words || [];
    var r = rnd((k + 1) * 31 + W.length);
    h.push('<div class="cp-ph' + (first ? '' : ' cp-newpage') + '">' +
      '<div class="cp-chips">' + esc(p.lab) + '</div><h1>' + esc(p.kr) + '</h1>' +
      (p.en ? '<p class="cp-ent">' + esc(p.en) + '</p>' : '') +
      (p.sum ? '<p class="cp-sum"><b style="color:#065A88;margin-right:6px">요지</b>' + esc(p.sum) + '</p>' : '') + '</div>');

    /* 원지문 */
    h.push('<h2>원지문<small>번호는 어휘 정리 번호와 같아요</small></h2>');
    h.push('<p class="cp-keys"><span><b class="cp-s">★</b> 빨강: 반의어로 바뀌기 쉬운 어휘</span><span><b class="cp-t">◆</b> 밑줄: 주제 연관 어휘</span><span style="color:#065A88;font-weight:700">파랑</span>: 동의어로 바뀌기 좋은 어휘</p>');
    h.push('<div class="cp-text">' + lines(p, function (i) {
      var w = W[i]; if (!w) return '';
      var t = w.t || w.c || w.h, c = w.c || t, j = t.indexOf(c);
      var pre = j > 0 ? t.slice(0, j) : '', post = j >= 0 ? t.slice(j + c.length) : '';
      if (j < 0) c = t;
      return esc(pre) + '<span class="cp-w' + (w.star ? ' cp-ws' : '') + (w.topic ? ' cp-wt' : '') + '">' + esc(c) + '</span><sup>' + (i + 1) + '</sup>' + esc(post);
    }) + '</div>');
    if (p.foot) h.push('<p class="cp-foot">' + esc(p.foot) + '</p>');
    if (p.kolines && p.kolines.length) {
      h.push('<div class="cp-ko">' + p.kolines.map(function (segs) {
        return '<p>' + segs.map(function (s) {
          if (typeof s !== 'number') return esc(s);
          var w = W[s] || {}; return '<b>' + esc(w.kc || w.ko || '') + '</b><sup>' + (s + 1) + '</sup>';
        }).join('') + '</p>';
      }).join('') + '</div>');
    }

    /* 어휘 정리 */
    /* 어휘 정리는 제목과 표를 한 덩어리로: 한 쪽에 안 들어가면 통째로 다음 쪽으로 (2026-11-30 원장님 요청: 표가 두 쪽에 걸쳐 둘째 쪽 위가 붙어 나옴) */
    h.push('<div class="cp-keep"><h2>어휘 정리<small>≒ 동의어 · ↔ 반의어</small></h2>');
    h.push('<table class="cp-vt"><thead><tr><th>No</th><th>본문 어휘</th><th>문맥상 뜻</th><th>≒ 동의어</th><th>↔ 반의어</th></tr></thead><tbody>' +
      W.map(function (w, i) {
        return '<tr' + (w.star && w.topic ? ' class="cp-both"' : '') + '><td class="cp-no">' + (i + 1) + ' ' + mk(w) + '</td><td class="cp-h">' + esc(w.h) + '</td><td>' + esc(w.ko) + '</td><td class="cp-l">' + esc((w.syn || []).join(', ')) + '</td><td class="cp-l">' + esc((w.ant || []).join(', ') || '—') + '</td></tr>';
      }).join('') + '</tbody></table></div>');

    /* 2단계 문맥 속 고르기 (동의어 하나와 반의어 하나 중 고르기) */
    var pick = W.map(function (w) {
      var a = (w.st && w.st[0]) || (w.syn && w.syn[0]) || w.h, b = w.x || (w.ant && w.ant[0]) || '';
      return { ok: a, flip: r() < 0.5, b: b };
    });
    h.push('<div class="cp-keep"><h2>2단계 · 문맥 속 고르기<small>문맥에 맞는 쪽에 ○</small></h2>');
    h.push('<div class="cp-text">' + lines(p, function (i) {
      var q = pick[i]; if (!q || !q.b) return esc((W[i] || {}).t || '');
      var x = q.flip ? [q.b, q.ok] : [q.ok, q.b];
      return '<span class="cp-pk"><i>' + esc(x[0]) + '</i><em>/</em><i>' + esc(x[1]) + '</i></span><sup>' + (i + 1) + '</sup>';
    }) + '</div></div>');

    /* 3단계 어휘 추론 · 변형 */
    var S = p.sets || [];
    if (S.length) {
      h.push('<h2 class="cp-newpage">3단계 · 어휘 추론 · 변형<small>세트 ' + S.length + '개 · 밑줄 다섯 곳 중 한 곳만 문맥에 맞지 않아요</small></h2>');
      S.forEach(function (set, si) {
        h.push('<div class="cp-set"><p class="cp-stem">세트 ' + (si + 1) + '. 밑줄 친 부분 중, 문맥상 낱말의 쓰임이 적절하지 않은 것은?</p><div class="cp-text">' +
          lines(p, function (i) {
            var pos = set.idx.indexOf(i), w = W[i] || {};
            if (pos < 0) return esc(w.t || '');
            return num(NUM[pos]) + '&nbsp;<span class="cp-ul">' + esc(set.show[pos]) + '</span>';
          }) + '</div><div class="cp-opts">' + NUM.slice(0, 5).map(num).join('') + '</div></div>');
      });
    }

    /* 정답 */
    h.push('<h2 class="cp-newpage">정답과 해설 · ' + esc(p.lab) + '</h2><div class="cp-ans">');
    h.push('<span class="cp-lab">2단계 · 문맥 속 고르기</span><div class="cp-pgrid">' + W.map(function (w, i) {
      return '<div><b>' + (i + 1) + '</b><span class="cp-en">' + esc(pick[i].ok) + '</span></div>';
    }).join('') + '</div>');
    if (S.length) {
      h.push('<span class="cp-lab">3단계 · 어휘 추론 · 변형</span>');
      S.forEach(function (set, si) {
        var wi = set.idx[set.wrong], w = W[wi] || {};
        h.push('<div class="cp-row"><b>세트 ' + (si + 1) + '</b><p><b>' + num(NUM[set.wrong]) + '</b> <i>' + esc(set.show[set.wrong]) + '</i> → 반의어예요. 원문 <b class="cp-en">' + esc(w.t || w.h) + '</b>(' + esc(w.ko) + ') 자리라 <i>' + esc((w.st || w.syn || []).join(', ')) + '</i> 같은 말이 와야 해요.</p></div>');
      });
    }
    h.push('</div>');
    return h.join('\n');
  }

  function build(which) {
    var ps = D.passages, list;
    if (which === 'one') {
      var b = document.querySelector('#ptabs button[aria-pressed="true"]');
      var k = b ? +b.getAttribute('data-i') : 0;
      list = [k];
    } else list = ps.map(function (_, i) { return i; });
    var h = [];
    var logo = document.querySelector('.brand .logo, .promo .logo');
    h.push('<div class="cp-top">' + (logo ? '<span class="logo" role="img" aria-label="코코스학원"></span>' : '<b>코코스학원</b>') +
      '<span>코코스학원 동의어·반의어 · cocosedu.kr</span></div>');
    if (D.chips) h.push('<div class="cp-chips" style="margin-bottom:2px">' + D.chips.map(esc).join(' · ') + '</div>');
    list.forEach(function (k, n) { h.push(passage(ps[k], k, n === 0)); });
    var share = document.querySelector('.promo .share');
    var url = location.href.split('#')[0].split('?')[0];
    var d = new Date();
    h.push('<div class="cp-end"><p><b>코코스학원</b> · 학습과 컨설팅을 하나로 · 상담 031-752-3334 · cocosedu.kr</p>' +
      (D.footer ? '<p>' + esc(D.footer) + '</p>' : '') +
      (share ? '<p>' + esc(share.textContent.replace(/\s+/g, ' ').trim()) + '</p>' : '') +
      '<p>온라인 학습지 주소: ' + esc(url) + ' · 저장한 날 ' + d.getFullYear() + '.' + (d.getMonth() + 1) + '.' + d.getDate() + '</p></div>');
    var box = document.getElementById('cocos-print');
    if (!box) { box = document.createElement('div'); box.id = 'cocos-print'; document.body.appendChild(box); }
    box.innerHTML = h.join('\n');
  }

  function inApp() { return /KAKAOTALK|NAVER\(inapp|Instagram|FBAN|FBAV|Line\//i.test(navigator.userAgent || ''); }
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/></svg>';

  /* 앱 안 브라우저(카카오톡·네이버 등)에서 바로 바깥 브라우저로 여는 버튼 (2026-10-17) */
  function extUrl() {
    var u = location.href, ua = navigator.userAgent || '';
    if (/KAKAOTALK/i.test(ua)) return 'kakaotalk://web/openExternal?url=' + encodeURIComponent(u);
    if (/Android/i.test(ua) && /^https?:/.test(u)) return 'intent://' + u.replace(/^https?:\/\//, '') + '#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=' + encodeURIComponent(u) + ';end';
    return '';
  }
  function tipHtml() {
    var x = extUrl(), ios = /iPhone|iPad|iPod/i.test(navigator.userAgent || '');
    var name = /KAKAOTALK/i.test(navigator.userAgent || '') ? (ios ? '사파리로 열기' : '다른 브라우저로 열기') : '크롬으로 열기';
    return '카카오톡·네이버 앱 안에서는 PDF 저장이 안 될 수 있어요. ' + (x ? '아래 버튼을 누르면 바로 열려요. 열린 화면에서 PDF 버튼을 다시 눌러 주세요.' : '화면 오른쪽 위(또는 아래) 메뉴에서 <b>‘다른 브라우저로 열기’</b>를 누른 뒤 다시 눌러 주세요.') +
      (x ? '<br><a class="cocos-ext" href="' + x + '">' + name + ' ↗</a>' : '');
  }
  /* 인쇄 창이 뜨지 않는 곳(다른 앱 안에서 연 화면 등) 대비: 누른 뒤 1.5초 안에 인쇄가 시작되지 않으면
     '반응이 없다'로 끝나지 않게 다른 브라우저로 여는 방법을 보여 준다 (2026-12-24 원장님 제보) */
  function doPrint(after) {
    var ok = false;
    function yes() { ok = true; var t = document.getElementById('cocos-pdf-tip'); if (t && t.getAttribute('data-late')) t.remove(); }
    window.addEventListener('beforeprint', yes);
    try { window.print(); } catch (e) {}
    setTimeout(function () {
      if (ok || document.hidden || document.getElementById('cocos-pdf-tip')) return;
      var ua = navigator.userAgent || '', x = extUrl(), ios = /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1), locked = false;
      /* 크롬 앱 안 창(커스텀 탭): 다른 앱에서 누른 링크가 크롬 모양의 창으로 열린 것. 여기서는 크롬으로 여는 링크를 눌러도
         같은 창에 그대로 남으므로, 버튼 대신 ⋮ 메뉴로 나가는 길을 알려 준다 (2026-12-24 원장님 안드로이드에서 확인) */
      var tab = /Android/i.test(ua) && !/; wv\)/.test(ua) && !/KAKAOTALK/i.test(ua); if (tab) x = '';
      try { locked = !!localStorage.getItem('cocos-lock-v1') && !!document.querySelector('meta[name="robots"][content*="noindex"]'); } catch (e) {}
      var tip = document.createElement('p'); tip.id = 'cocos-pdf-tip'; tip.setAttribute('data-late', '1'); tip.setAttribute('role', 'status');
      tip.innerHTML = '<b>인쇄 창이 뜨지 않았나요?</b> 지금 연 화면(다른 앱 안에서 열린 화면)에서는 PDF 저장이 막혀 있을 수 있어요. ' +
        (tab ? '아래 <b>주소 복사</b>를 누르고, <b>크롬 앱을 직접 열어</b> 주소창에 붙여 넣은 뒤 PDF 버튼을 다시 눌러 주세요. (오른쪽 위 ⋮ 메뉴에 ‘Chrome에서 열기’가 보이면 그걸 눌러도 돼요.)' : x ? '<b>크롬으로 열기</b>를 누른 뒤 PDF 버튼을 다시 눌러 주세요.' : '주소를 복사해 <b>' + (ios ? '사파리' : '크롬이나 엣지') + '</b>에 붙여 넣어 열고 PDF 버튼을 다시 눌러 주세요.') +
        (locked ? ' 처음 한 번은 비밀번호를 다시 넣어야 할 수 있어요.' : '') + '<br>' +
        (x ? '<a class="cocos-ext" href="' + x + '">크롬으로 열기 ↗</a> ' : '') + '<a class="cocos-ext" href="#" data-copy="1">주소 복사</a>';
      after.parentNode.insertBefore(tip, after.nextSibling);
      tip.querySelector('[data-copy]').addEventListener('click', function (e) {
        e.preventDefault(); var a = this, u = location.href.split('#')[0];
        function done() { a.textContent = '복사했어요 ✓'; }
        function old() {
          var i = document.createElement('textarea'); i.value = u; i.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(i); i.select(); i.setSelectionRange(0, 9999);
          var y = false; try { y = document.execCommand('copy'); } catch (er) {} i.remove();
          if (y) done(); else window.prompt('이 주소를 복사해 주세요', u);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(done, old); else old();
      });
      try { tip.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {}
    }, 1500);
  }
  function start() {
    var st = document.createElement('style'); st.id = 'cocos-print-css'; st.textContent = CSS; document.head.appendChild(st);
    var anchor = document.querySelector('header .jump') || document.querySelector('header h1');
    if (!anchor) return;
    var row = document.createElement('div'); row.id = 'cocos-pdf-row';
    var many = D.passages.length > 1;
    row.innerHTML = (many ? '<button type="button" class="cocos-pdf-btn" data-w="one">' + ICON + '지금 보는 지문 PDF</button>' : '') +
      '<button type="button" class="cocos-pdf-btn" data-w="all">' + ICON + (many ? '전체 지문 PDF (' + D.passages.length + '개)' : 'PDF로 저장') + '</button>' +
      '<small>원지문·해석·어휘 정리·문맥 속 고르기·어휘 추론 변형·정답을 PDF로 저장해 패드에서 필기하며 공부할 수 있어요.</small>';
    anchor.parentNode.insertBefore(row, anchor.nextSibling);
    var last = 'all';
    row.addEventListener('click', function (e) {
      var b = e.target.closest('.cocos-pdf-btn'); if (!b) return;
      var old = document.getElementById('cocos-pdf-tip'); if (old) old.remove();
      if (inApp()) {
        var tip = document.createElement('p'); tip.id = 'cocos-pdf-tip';
        tip.innerHTML = tipHtml();
        row.appendChild(tip);
      }
      last = b.getAttribute('data-w'); build(last);
      doPrint(row.querySelector('.cocos-pdf-btn[data-w="all"]'));
    });
    window.addEventListener('beforeprint', function () { if (!document.getElementById('cocos-print')) build(many ? 'one' : 'all'); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

/* 동의어·반의어 머리말 아래 '온라인 학습지 목차 · 단어게임' 바로 가기 (2026-10-26 원장님 요청)
   - 단어게임 머리말의 관련 학습지 링크와 같은 모양. 주소로 짝 페이지를 찾고, 실제로 있을 때만 보인다.
     syn/2025-10-g2 → study/2025-10-g2/ · game/2025-10-g2/
     syn/ce1min-1 → textbook/ce1min/1/ · game/ce1min-1/   (스페셜 레슨 ce1min-s1 → textbook/ce1min/s1/)
     syn/2026-2-mid-dongkwang-g1 → school/2026-2-mid/dongkwang-g1/ (기말 syn/2026-2-final-… → school/2026-2-final/…, 2026-11-04) */
(function () {
  'use strict';
  var D = window.DATA;
  if (!D || !D.passages || window.__cocosSynLinks) return;
  var m = location.pathname.match(/^(.*\/)syn\/([^\/]+)\/?/);
  if (!m) return;
  window.__cocosSynLinks = true;
  var root = m[1], slug = m[2], toc = null, t;
  if (/^(\d{4}-\d{2}-g\d|suneung-\d{4}-\d{2})$/.test(slug) || /^olympos/.test(slug)) toc = 'study/' + slug + '/';
  else if ((t = slug.match(/^(\d{4}-\d-(?:mid|final))-(.+-g\d)$/))) toc = 'school/' + t[1] + '/' + t[2] + '/';
  else if ((t = slug.match(/^([a-z][a-z0-9]*?)-(s?\d+)$/))) toc = 'textbook/' + t[1] + '/' + t[2] + '/';
  var cand = [];
  if (toc) cand.push(['온라인 학습지 목차', root + toc]);
  cand.push(['단어게임', root + 'game/' + slug + '/']);

  var css = document.createElement('style');
  css.textContent = '#syn-links{display:none;flex-wrap:wrap;gap:6px 14px;font-size:14px;margin:10px 0 2px}' +
    '#syn-links a{color:var(--accent,#0A7FBF);text-decoration:none;border-bottom:1px solid color-mix(in srgb,var(--accent,#0A7FBF) 35%,transparent)}' +
    '#syn-links a:hover{border-bottom-color:var(--accent,#0A7FBF)}' +
    '@media print{#syn-links{display:none!important}}';
  document.head.appendChild(css);
  var nav = document.createElement('nav');
  nav.id = 'syn-links'; nav.setAttribute('aria-label', '관련 학습지');
  var anchor = document.querySelector('header .jump') || document.querySelector('header h1');
  if (!anchor) return;
  anchor.parentNode.insertBefore(nav, anchor);
  cand.forEach(function (c, i) {
    var a = document.createElement('a');
    a.href = c[1]; a.textContent = c[0] + ' →'; a.style.display = 'none'; a.style.order = i;
    nav.appendChild(a);
    try {
      fetch(c[1], { method: 'HEAD' }).then(function (r) {
        if (r.ok) { a.style.display = ''; nav.style.display = 'flex'; }
      }).catch(function () {});
    } catch (e) {}
  });
})();

/* 1단계 동의어·반의어 퀴즈: 밑줄은 본문 낱말에만(2026-10-27 원장님 지적).
   어휘 데이터의 t(바꿔 넣는 범위, 예 'a dear'·'excelled at'·'allows animals to learn')를 그대로 밑줄 치면
   관사·목적어까지 밑줄이 그어져 보기(close·distant 같은 낱말 하나)와 어긋난다. 범위 안에서 c(본문 낱말)만,
   표제어 h가 'excel at'처럼 전치사까지면 바로 뒤의 그 전치사까지 밑줄을 긋는다. 페이지마다 들어 있는
   ctxHTML을 여기서 바꿔 끼우고, 이미 그려진 첫 문제는 다시 그린다. */
(function () {
  try {
    if (typeof window.ctxHTML !== 'function' || window.__cocosCtxFix) return;
    window.__cocosCtxFix = true;
    var B = "A-Za-z’'-";
    function e(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function r(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
    function find(hay, needle) {
      var m = new RegExp('(^|[^' + B + '])(' + r(needle) + ')(?![' + B + '])').exec(hay);
      return m ? m.index + m[1].length : -1;
    }
    function core(w) {
      var t = w.t, c = w.c;
      if (!c || c === t) return null;
      var s = find(t, c); if (s < 0) return null;
      var end = s + c.length, hw = String(w.h || '').split(/\s+/), cw = c.split(/\s+/);
      if (hw.length > cw.length) {
        var tail = hw.slice(cw.length).join(' ');
        if (/^[a-z’' ]+$/i.test(tail) && t.slice(end, end + 1 + tail.length).toLowerCase() === ' ' + tail.toLowerCase() &&
            !new RegExp('[' + B + ']').test(t.charAt(end + 1 + tail.length) || '')) end += 1 + tail.length;
      }
      return [s, end];
    }
    window.ctxHTML = function (w, tag) {
      var ctx = String(w.ctx || ''), s = find(ctx, w.t);
      if (s < 0) return e(ctx);
      var sp = w.t, k = core(w) || [0, sp.length];
      return e(ctx.slice(0, s)) + e(sp.slice(0, k[0])) + '<' + tag + '>' + e(sp.slice(k[0], k[1])) + '</' + tag + '>' +
        e(sp.slice(k[1])) + e(ctx.slice(s + sp.length));
    };
    if (typeof window.wdraw === 'function' && window.wset && window.wset.length && window.wi === 0 &&
        !document.querySelector('#wq .opt[disabled]')) window.wdraw();
  } catch (err) {}
})();
