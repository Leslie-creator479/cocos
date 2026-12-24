/* 코코스 단어게임 '단어 목록·시험지 PDF' (모든 단어게임 페이지가 함께 쓰는 파일)
   - 머리에 버튼을 넣고, 누르면 고를 것(단어 목록 / 뜻 쓰기 시험지 / 영어 쓰기 시험지)을 보여 준다.
   - 범위는 게임 화면의 '범위 고르기'에서 고른 지문을 따른다(안 골랐으면 전체).
   - 시험지는 순서를 섞고, 맨 뒤에 정답을 붙인다. PDF는 학생 기기에서 만들어진다.
   이 파일 하나를 고치면 모든 단어게임 페이지의 PDF 모양이 함께 바뀐다. */
/* 밑줄이 g·p·q·y 같은 글자 아래에서 끊기지 않게(2026-10-25 원장님 요청): 화면·PDF 모두 */
(function () {
  try {
    if (document.getElementById('cocos-ul-fix')) return;
    var s = document.createElement('style'); s.id = 'cocos-ul-fix';
    s.textContent = 'u,ins,.u,[style*="underline"]{text-decoration-skip-ink:none;-webkit-text-decoration-skip:none;text-decoration-skip:none}';
    (document.head || document.documentElement).appendChild(s);
  } catch (e) {}
})();

/* 1단계 '단어 먼저 익히기'의 '단어 전체 듣기'(assets/game-listen.js)를 함께 불러온다(2026-10-23). */
(function () {
  try {
    var me = document.currentScript;
    if (!me || !me.src || window.__cocosGameListenLoad) return;
    window.__cocosGameListenLoad = true;
    var s = document.createElement('script');
    s.src = me.src.replace(/print-game\.js([?#].*)?$/, 'game-listen.js');
    (document.body || document.head).appendChild(s);
  } catch (e) {}
})();
(function () {
  'use strict';
  var D = window.DATA;
  var U = (D && D.unit) || '지문';  // 단어장 페이지는 DATA.unit = 'Day'
  if (!D || !D.W || !D.P || window.__cocosPrintGame) return;
  window.__cocosPrintGame = true;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function shuffle(a, seed) {
    a = a.slice(); var s = seed * 9301 + 49297;
    for (var i = a.length - 1; i > 0; i--) { s = (s * 9301 + 49297) % 233280; var j = Math.floor(s / 233280 * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  var WORDS = D.W.map(function (r, i) { return { i: i, w: r[0], p: r[1] || '', m: r[2] || '', g: r[3] }; });

  function chosen() {
    var on = document.querySelectorAll('#range .rchip.on, #range .rchip[aria-pressed="true"]');
    var nos = {}; for (var i = 0; i < on.length; i++) nos[on[i].textContent.trim()] = 1;
    var gs = D.P.map(function (p, g) { return g; }).filter(function (g) { return nos[String(D.P[g].no)]; });
    return gs.length ? gs : D.P.map(function (p, g) { return g; });
  }
  function rangeLabel(gs) {
    if (gs.length === D.P.length) return '전체 ' + D.P.length + '개 ' + U;
    var a = gs.map(function (g) { return D.P[g].no; });
    var tail = a.every(function (x) { return /^[\d~-]+$/.test(String(x)); }) ? '번' : '';
    return a.length > 8 ? a.slice(0, 8).join(', ') + ' 외 ' + (a.length - 8) + '개 ' + U : a.join(', ') + tail;
  }

  var CSS = [
    '#cocos-pdf-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:14px}',
    '.cocos-pdf-btn{display:inline-flex;align-items:center;gap:7px;font:inherit;font-size:15px;font-weight:700;padding:9px 16px;border-radius:999px;border:1.5px solid var(--accent,#0A7FBF);background:var(--card,#fff);color:var(--accent-ink,#065A88);cursor:pointer}',
    '.cocos-pdf-btn.go{background:var(--accent,#0A7FBF);color:#fff}',
    '.cocos-pdf-btn svg{width:18px;height:18px}',
    '#cocos-pdf-row>small{font-size:13px;color:var(--muted,#5B6278);flex-basis:100%}',
    '#cocos-pdf-panel{flex-basis:100%;background:var(--card,#fff);border:1px solid var(--line,#DDE0EA);border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:8px}',
    '#cocos-pdf-panel[hidden]{display:none}',
    '#cocos-pdf-panel label{display:flex;align-items:center;gap:8px;font-size:15px;cursor:pointer}',
    '#cocos-pdf-panel input{width:18px;height:18px;accent-color:var(--accent,#0A7FBF)}',
    '#cocos-pdf-panel .rg{font-size:13.5px;color:var(--muted,#5B6278)}',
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
    '#cocos-print{--p-ink:#1B2033;--p-muted:#5B6278;--p-line:#D5D9E3;--p-acc:#0A7FBF;--p-acc-ink:#065A88;--p-soft:#E9F5FC;',
    '  color:var(--p-ink);font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:10pt;line-height:1.5;word-break:keep-all;',
    '  -webkit-print-color-adjust:exact;print-color-adjust:exact}',
    '#cocos-print *{box-sizing:border-box}',
    '#cocos-print p{margin:0}',
    '#cocos-print h1,#cocos-print h2{color:var(--p-ink);font-family:"Noto Sans KR","Apple SD Gothic Neo",sans-serif;letter-spacing:0}',
    '#cocos-print .cp-top{display:flex;justify-content:space-between;align-items:center;border-bottom:2.5px solid var(--p-acc);padding-bottom:6px;margin-bottom:8px}',
    '#cocos-print .cp-top .logo{display:inline-block;width:118px;height:27px}',
    '#cocos-print .cp-top span{font-size:9pt;color:var(--p-muted)}',
    '#cocos-print h1{font-size:15pt;margin:0 0 2px}',
    '#cocos-print .cp-sub{font-size:9.5pt;color:var(--p-muted);margin-bottom:6px}',
    '#cocos-print .cp-name{display:flex;gap:26px;font-size:10pt;margin:4px 0 8px}',
    '#cocos-print .cp-name span{border-bottom:1px solid var(--p-ink);min-width:110px;display:inline-block}',
    '#cocos-print .cp-newpage{break-before:page;page-break-before:always}',
    '#cocos-print h2{font-size:10.5pt;color:var(--p-acc-ink);background:var(--p-soft);border-radius:5px;padding:3px 9px;margin:10px 0 4px;break-after:avoid;page-break-after:avoid}',
    '#cocos-print .cp-grid{columns:2;column-gap:16px}',
    '#cocos-print .cp-r{display:grid;grid-template-columns:24px minmax(0,1fr) 22px minmax(0,1.25fr);gap:5px;align-items:end;padding:3px 0;border-bottom:1px solid var(--p-line);break-inside:avoid}',
    '#cocos-print .cp-r .n{color:var(--p-muted);font-size:8pt;padding-bottom:1px}',
    '#cocos-print .cp-r .w{font-family:"Source Serif 4",Georgia,serif;font-weight:600;font-size:10.5pt}',
    '#cocos-print .cp-r .p{font-size:7.8pt;color:var(--p-acc-ink);background:var(--p-soft);border-radius:3px;text-align:center;align-self:center}',
    '#cocos-print .cp-r .m{font-size:9.4pt}',
    '#cocos-print .cp-r .b{height:20px}',
    '#cocos-print .cp-t .cp-r{padding:6px 0 3px}',
    '#cocos-print .cp-key{columns:3;column-gap:14px;font-size:8.8pt}',
    '#cocos-print .cp-key div{break-inside:avoid;padding:1px 0;border-bottom:1px dotted var(--p-line)}',
    '#cocos-print .cp-key b{color:var(--p-acc);display:inline-block;min-width:26px}',
    '#cocos-print .cp-key i{font-style:normal;font-family:"Source Serif 4",Georgia,serif}',
    '#cocos-print .cp-end{margin-top:14px;padding-top:7px;border-top:2px solid var(--p-acc);font-size:8.5pt;color:var(--p-muted);break-inside:avoid}',
    '#cocos-print .cp-end p{margin:2px 0}',
    '#cocos-print .cp-end b{color:var(--p-ink)}'
  ].join('\n');

  function head(title, sub, name) {
    var logo = document.querySelector('.brand .logo, .promo .logo');
    return '<div class="cp-top">' + (logo ? '<span class="logo" role="img" aria-label="코코스학원"></span>' : '<b>코코스학원</b>') +
      '<span>코코스학원 단어게임 · cocosedu.kr</span></div><h1>' + esc(title) + '</h1><p class="cp-sub">' + esc(sub) + '</p>' +
      (name ? '<div class="cp-name">이름 <span></span> 날짜 <span></span> 점수 <span style="min-width:70px"></span> / ' + name + '</div>' : '');
  }

  function build(opt) {
    var gs = chosen(), label = (D.label || '') + ' · ' + rangeLabel(gs);
    var list = WORDS.filter(function (v) { return gs.indexOf(v.g) > -1; });
    var h = [], first = true;
    function page() { var c = first ? '' : ' class="cp-newpage"'; first = false; return c; }

    if (opt.list) {
      h.push('<div' + page() + '>' + head('단어 목록', label + ' · 단어 ' + list.length + '개'));
      gs.forEach(function (g) {
        var ws = list.filter(function (v) { return v.g === g; }); if (!ws.length) return;
        h.push('<h2>' + esc(D.P[g].no) + (/^[\d~-]+$/.test(String(D.P[g].no)) ? '번' : '') + ' · ' + esc(D.P[g].topic || '') + '</h2><div class="cp-grid">' + ws.map(function (v, k) {
          return '<div class="cp-r"><span class="n">' + (k + 1) + '</span><span class="w">' + esc(v.w) + '</span><span class="p">' + esc(v.p) + '</span><span class="m">' + esc(v.m) + '</span></div>';
        }).join('') + '</div>');
      });
      h.push('</div>');
    }
    var seed = gs.reduce(function (a, g) { return a * 31 + g + 7; }, list.length) % 100000;
    var mixed = shuffle(list, seed);
    if (opt.mean) {
      h.push('<div' + page() + ' >' + head('단어 시험 · 뜻 쓰기', label + ' · 영어 단어를 보고 우리말 뜻을 쓰세요. 순서는 섞여 있어요.', mixed.length));
      h.push('<div class="cp-grid cp-t">' + mixed.map(function (v, k) {
        return '<div class="cp-r"><span class="n">' + (k + 1) + '</span><span class="w">' + esc(v.w) + '</span><span class="p">' + esc(v.p) + '</span><span class="b" style="border-bottom:1px solid #1B2033"></span></div>';
      }).join('') + '</div></div>');
    }
    var mixed2 = shuffle(list, seed + 13);
    if (opt.spell) {
      h.push('<div' + page() + '>' + head('단어 시험 · 영어 쓰기', label + ' · 우리말 뜻을 보고 영어 단어를 쓰세요. 순서는 섞여 있어요.', mixed2.length));
      h.push('<div class="cp-grid cp-t">' + mixed2.map(function (v, k) {
        return '<div class="cp-r" style="grid-template-columns:24px minmax(0,1.25fr) 22px minmax(0,1fr)"><span class="n">' + (k + 1) + '</span><span class="m">' + esc(v.m) + '</span><span class="p">' + esc(v.p) + '</span><span class="b" style="border-bottom:1px solid #1B2033"></span></div>';
      }).join('') + '</div></div>');
    }
    if (opt.mean || opt.spell) {
      h.push('<div class="cp-newpage">' + head('시험지 정답', label));
      if (opt.mean) h.push('<h2>뜻 쓰기</h2><div class="cp-key">' + mixed.map(function (v, k) { return '<div><b>' + (k + 1) + '</b>' + esc(v.m) + '</div>'; }).join('') + '</div>');
      if (opt.spell) h.push('<h2>영어 쓰기</h2><div class="cp-key">' + mixed2.map(function (v, k) { return '<div><b>' + (k + 1) + '</b><i>' + esc(v.w) + '</i></div>'; }).join('') + '</div>');
      h.push('</div>');
    }
    var share = document.querySelector('.promo .share');
    var url = location.href.split('#')[0].split('?')[0];
    var d = new Date();
    h.push('<div class="cp-end"><p><b>코코스학원</b> · 학습과 컨설팅을 하나로 · 상담 031-752-3334 · cocosedu.kr</p>' +
      (D.meta && D.meta.source ? '<p>' + esc(D.meta.source) + '</p>' : '') +
      (share ? '<p>' + esc(share.textContent.replace(/\s+/g, ' ').trim()) + '</p>' : '') +
      '<p>단어게임 주소: ' + esc(url) + ' · 저장한 날 ' + d.getFullYear() + '.' + (d.getMonth() + 1) + '.' + d.getDate() + '</p></div>');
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
    var anchor = document.querySelector('header #links') || document.querySelector('header .gist') || document.querySelector('header h1');
    if (!anchor) return;
    var row = document.createElement('div'); row.id = 'cocos-pdf-row';
    row.innerHTML = '<button type="button" class="cocos-pdf-btn" id="cocos-pdf-open">' + ICON + '단어 목록·시험지 PDF</button>' +
      '<small>아래 ‘범위 고르기’에서 고른 ' + U + '의 단어로 만들어요. 안 고르면 전체 단어로 만들어요.</small>' +
      '<div id="cocos-pdf-panel" hidden>' +
      '<p class="rg" id="cocos-pdf-rg"></p>' +
      '<label><input type="checkbox" id="cp-o-list" checked> 단어 목록 (' + U + '별 · 뜻 포함)</label>' +
      '<label><input type="checkbox" id="cp-o-mean" checked> 뜻 쓰기 시험지</label>' +
      '<label><input type="checkbox" id="cp-o-spell" checked> 영어 쓰기 시험지</label>' +
      '<div><button type="button" class="cocos-pdf-btn go" id="cocos-pdf-go">' + ICON + 'PDF 만들기</button></div></div>';
    anchor.parentNode.insertBefore(row, anchor.nextSibling);
    var panel = document.getElementById('cocos-pdf-panel');
    function refresh() {
      var gs = chosen(), n = WORDS.filter(function (v) { return gs.indexOf(v.g) > -1; }).length;
      document.getElementById('cocos-pdf-rg').textContent = '지금 범위: ' + rangeLabel(gs) + ' · 단어 ' + n + '개';
    }
    function showTip() {
      var old = document.getElementById('cocos-pdf-tip'); if (old) old.remove();
      if (!inApp()) return;
      var tip = document.createElement('p'); tip.id = 'cocos-pdf-tip';
      tip.innerHTML = tipHtml();
      row.insertBefore(tip, panel);  // 버튼 바로 아래(패널 위)에 보이게
      try { tip.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {}
    }
    document.getElementById('cocos-pdf-open').addEventListener('click', function () { panel.hidden = !panel.hidden; refresh(); if (!panel.hidden) showTip(); });
    document.addEventListener('click', function (e) { if (!panel.hidden && e.target.closest && e.target.closest('#range')) setTimeout(refresh, 0); });
    document.getElementById('cocos-pdf-go').addEventListener('click', function () {
      var opt = { list: document.getElementById('cp-o-list').checked, mean: document.getElementById('cp-o-mean').checked, spell: document.getElementById('cp-o-spell').checked };
      if (!opt.list && !opt.mean && !opt.spell) { opt.list = true; document.getElementById('cp-o-list').checked = true; }
      showTip();
      build(opt);
      doPrint(this);
    });
    window.addEventListener('beforeprint', function () { if (!document.getElementById('cocos-print')) build({ list: true, mean: true, spell: true }); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
