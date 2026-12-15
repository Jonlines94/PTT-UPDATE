/* PTT Solutions — site behaviour. Everything degrades gracefully without JS. */
(function () {
  'use strict';
  var CFG = window.PTT || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Navigation ---------- */
  var nav = $('#mainnav'), burger = $('#burger'), scrim = $('#scrim');
  function setNav(open) {
    if (!nav) return;
    nav.classList.toggle('open', open);
    scrim && scrim.classList.toggle('on', open);
    burger && burger.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) { var c = $('.nav-close', nav); c && c.focus(); } else if (burger && document.activeElement && nav.contains(document.activeElement)) burger.focus();
  }
  burger && burger.addEventListener('click', function () { setNav(true); });
  scrim && scrim.addEventListener('click', function () { setNav(false); });
  $$('.nav-close').forEach(function (b) { b.addEventListener('click', function () { setNav(false); }); });
  $$('.has-menu > button').forEach(function (b) {
    b.addEventListener('click', function () {
      var li = b.parentNode, open = !li.classList.contains('open');
      $$('.has-menu.open').forEach(function (o) { o.classList.remove('open'); $('button', o).setAttribute('aria-expanded', 'false'); });
      li.classList.toggle('open', open); b.setAttribute('aria-expanded', open);
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      setNav(false);
      $$('.has-menu.open').forEach(function (o) { o.classList.remove('open'); $('button', o).setAttribute('aria-expanded', 'false'); });
    }
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.has-menu')) $$('.has-menu.open').forEach(function (o) { o.classList.remove('open'); $('button', o).setAttribute('aria-expanded', 'false'); });
  });

  /* ---------- Reveal + hero parallax ---------- */
  var rv = $$('.rv');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });
  var hb = $('.hero-bg');
  if (hb && !reduce) {
    var tick = false;
    addEventListener('scroll', function () {
      if (tick) return; tick = true;
      requestAnimationFrame(function () { var y = Math.min(scrollY, 900); hb.style.setProperty('--py', (y * 0.12) + 'px'); tick = false; });
    }, { passive: true });
  }

  /* ---------- Image fallback ---------- */
  function imgFail(img) { var p = img.closest('.pimg'); if (p) p.classList.add('noimg'); }
  $$('.pimg img').forEach(function (img) {
    img.addEventListener('error', function () { imgFail(img); });
    if (img.complete && img.naturalWidth === 0 && img.getAttribute('src')) imgFail(img);
  });

  /* ---------- Quote list ---------- */
  var KEY = 'ptt_quote_v1';
  function getQ() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function setQ(q) { try { localStorage.setItem(KEY, JSON.stringify(q)); } catch (e) {} paintQ(); }
  function paintQ() {
    var n = getQ().length;
    $$('.quote-pill .count').forEach(function (c) { c.textContent = n; c.hidden = !n; });
    $$('[data-quote-add]').forEach(function (b) {
      var has = getQ().some(function (i) { return i.slug === b.dataset.slug; });
      b.textContent = has ? 'Added to quote' : 'Add to quote';
      b.setAttribute('aria-pressed', has);
    });
    renderQuotePage();
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-quote-add]');
    if (!b) return;
    var q = getQ(), i = q.findIndex(function (x) { return x.slug === b.dataset.slug; });
    if (i > -1) q.splice(i, 1); else q.push({ slug: b.dataset.slug, name: b.dataset.name });
    setQ(q);
  });
  function renderQuotePage() {
    var ul = $('#quote-items'); if (!ul) return;
    var q = getQ(), empty = $('#quote-empty'), hid = $('#f-items');
    ul.innerHTML = '';
    q.forEach(function (it) {
      var li = document.createElement('li');
      var a = document.createElement('a'); a.href = CFG.root + 'shop/' + it.slug + '/'; a.textContent = it.name;
      var r = document.createElement('button'); r.type = 'button'; r.textContent = 'Remove'; r.setAttribute('aria-label', 'Remove ' + it.name + ' from quote');
      r.addEventListener('click', function () { setQ(getQ().filter(function (x) { return x.slug !== it.slug; })); });
      li.appendChild(a); li.appendChild(r); ul.appendChild(li);
    });
    if (empty) empty.hidden = q.length > 0;
    ul.hidden = !q.length;
    if (hid) hid.value = q.map(function (i) { return i.name; }).join('; ');
  }
  paintQ();

  /* ---------- Shop filtering ---------- */
  var list = $('#plist');
  if (list) {
    var cards = $$('.pcard', list), q = $('#q'), sort = $('#sort'), count = $('#count'), none = $('#none'), stockOnly = $('#f-stock');
    var params = new URLSearchParams(location.search);
    if (q && params.get('q')) q.value = params.get('q');
    if (params.get('brand')) $$('input[name=brand]').forEach(function (c) { c.checked = c.value === params.get('brand'); });
    if (params.get('cat')) $$('input[name=cat]').forEach(function (c) { c.checked = c.value === params.get('cat'); });
    var order = cards.map(function (c) { return c; });
    function checked(n) { return $$('input[name=' + n + ']:checked').map(function (c) { return c.value; }); }
    function apply() {
      var term = (q && q.value || '').toLowerCase().trim().split(/\s+/).filter(Boolean), cats = checked('cat'), brands = checked('brand'), vis = 0;
      cards.forEach(function (c) {
        var hay = c.dataset.search, ok = term.every(function (t) { return hay.indexOf(t) > -1; });
        if (ok && cats.length) ok = cats.some(function (k) { return c.dataset.cats.split(' ').indexOf(k) > -1; });
        if (ok && brands.length) ok = brands.indexOf(c.dataset.brand) > -1;
        if (ok && stockOnly && stockOnly.checked) ok = c.dataset.stock === '1';
        c.hidden = !ok; if (ok) vis++;
      });
      var by = sort ? sort.value : 'featured', arr = order.slice();
      if (by === 'price-asc') arr.sort(function (a, b) { return a.dataset.price - b.dataset.price; });
      if (by === 'price-desc') arr.sort(function (a, b) { return b.dataset.price - a.dataset.price; });
      if (by === 'name') arr.sort(function (a, b) { return a.dataset.name.localeCompare(b.dataset.name); });
      arr.forEach(function (c) { list.appendChild(c); });
      if (count) count.textContent = vis + (vis === 1 ? ' product' : ' products');
      if (none) none.classList.toggle('show', vis === 0);
    }
    $$('#filters input, #filters select, #sort, #q').forEach(function (el) { el.addEventListener('input', apply); el.addEventListener('change', apply); });
    var rst = $('#reset'); rst && rst.addEventListener('click', function () { $$('#filters input[type=checkbox]').forEach(function (c) { c.checked = false; }); if (q) q.value = ''; if (sort) sort.value = 'featured'; apply(); });
    var fm = $('#filters'); fm && fm.addEventListener('submit', function (e) { e.preventDefault(); });
    apply();

    /* Compare */
    var bar = $('#comparebar'), dlg = $('#cmpdlg'), picked = [];
    function paintBar() {
      if (!bar) return;
      bar.classList.toggle('on', picked.length > 0);
      $('#cmp-n').textContent = picked.length;
      $('#cmp-go').disabled = picked.length < 2;
      $$('.cmp input').forEach(function (i) { if (!i.checked) i.disabled = picked.length >= 3; });
    }
    $$('.cmp input').forEach(function (i) {
      i.addEventListener('change', function () {
        var s = i.dataset.slug;
        picked = i.checked ? picked.concat(s) : picked.filter(function (x) { return x !== s; });
        paintBar();
      });
    });
    var clr = $('#cmp-clear'); clr && clr.addEventListener('click', function () { picked = []; $$('.cmp input').forEach(function (i) { i.checked = false; i.disabled = false; }); paintBar(); });
    var go = $('#cmp-go');
    go && go.addEventListener('click', function () {
      var items = picked.map(function (s) { return cards.filter(function (c) { return c.dataset.slug === s; })[0]; }).filter(Boolean);
      var labels = [], seen = {};
      var data = items.map(function (c) { var sp = JSON.parse(c.dataset.specs || '[]'), m = {}; sp.forEach(function (r) { m[r[0]] = r[1]; if (!seen[r[0]]) { seen[r[0]] = 1; labels.push(r[0]); } }); return { c: c, m: m }; });
      var h = '<table class="cmp-table"><thead><tr><th></th>' + data.map(function (d) { return '<th scope="col"><a href="' + d.c.dataset.href + '">' + esc(d.c.dataset.title) + '</a></th>'; }).join('') + '</tr></thead><tbody>';
      h += row('Brand', data.map(function (d) { return d.c.dataset.brand; }));
      h += row('Price (ex VAT)', data.map(function (d) { return d.c.dataset.pricelabel; }));
      h += row('Stock', data.map(function (d) { return d.c.dataset.stock === '1' ? 'In stock' : 'Out of stock'; }));
      labels.forEach(function (l) { h += row(l, data.map(function (d) { return d.m[l] || '—'; })); });
      $('#cmp-table').innerHTML = h + '</tbody></table>';
      dlg.showModal();
    });
    function row(l, vals) { return '<tr><th scope="row">' + esc(l) + '</th>' + vals.map(function (v) { return '<td>' + esc(v) + '</td>'; }).join('') + '</tr>'; }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    $$('[data-close]').forEach(function (b) { b.addEventListener('click', function () { dlg.close(); }); });
  }

  /* ---------- Enquiry wizard + submit ---------- */
  $$('form[data-enquiry]').forEach(function (form) {
    var steps = $$('fieldset.step', form), prog = $$('.wiz-progress span', form), cur = 0;
    var status = $('.form-status', form), next = $('[data-next]', form), back = $('[data-back]', form), send = $('[data-send]', form);
    function show(i) {
      cur = i;
      steps.forEach(function (s, n) { s.classList.toggle('active', n === i); });
      prog.forEach(function (p, n) { p.classList.toggle('done', n <= i); });
      if (back) back.hidden = i === 0;
      if (next) next.hidden = i === steps.length - 1;
      if (send) send.hidden = i !== steps.length - 1;
      var f = $('input,select,textarea', steps[i]); f && i > 0 && f.focus({ preventScroll: true });
    }
    function validStep(i) {
      var ok = true;
      $$('[required]', steps[i]).forEach(function (el) { if (!el.checkValidity()) { if (ok) el.reportValidity(); ok = false; } });
      return ok;
    }
    if (steps.length) {
      show(0);
      next && next.addEventListener('click', function () { if (validStep(cur)) show(cur + 1); });
      back && back.addEventListener('click', function () { show(cur - 1); });
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      for (var i = 0; i < steps.length; i++) if (!validStep(i)) { show(i); return; }
      var hp = $('[name=website]', form); if (hp && hp.value) return;
      var d = {}; new FormData(form).forEach(function (v, k) { if (k !== 'website') d[k] = v; });
      var items = $('#f-items'); if (items && getQ().length) d.quote_items = items.value;
      function say(cls, msg) { status.className = 'form-status show ' + cls; status.textContent = msg; status.focus && status.focus(); }
      if (CFG.endpoint) {
        send && (send.disabled = true);
        fetch(CFG.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(d) })
          .then(function (r) { if (!r.ok) throw new Error(r.status); say('ok', 'Thank you. Your enquiry has been sent and we will be in touch shortly.'); form.reset(); show(0); })
          .catch(function () { say('err', 'Sorry, that did not send. Please try again, or call ' + CFG.phone + ' or email ' + CFG.email + '.'); })
          .then(function () { send && (send.disabled = false); });
      } else {
        var body = Object.keys(d).map(function (k) { return k.replace(/_/g, ' ') + ': ' + d[k]; }).join('\n');
        location.href = 'mailto:' + CFG.email + '?subject=' + encodeURIComponent('Website enquiry: ' + (d.interest || 'general')) + '&body=' + encodeURIComponent(body);
        say('ok', 'Your email app should now open with your enquiry ready to send. If it does not, please email ' + CFG.email + ' or call ' + CFG.phone + '.');
      }
    });
  });
  /* Pre-select interest from query string, e.g. contact/?interest=Radio+hire */
  var qi = new URLSearchParams(location.search).get('interest'), si = $('#f-interest');
  if (qi && si) { $$('option', si).forEach(function (o) { if (o.value === qi || o.textContent === qi) si.value = o.value; }); }
})();

/* Mailing list sign-up: posts to FORM_ENDPOINT when set, otherwise opens an email to the business */
(function(){
  var f=document.querySelector('form[data-signup]'); if(!f) return;
  var msg=f.querySelector('.a-signup-msg');
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var em=f.email.value.trim();
    if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)){msg.textContent='Please enter a valid email address.';f.email.focus();return;}
    var ep=f.getAttribute('data-endpoint');
    if(ep){
      var fd=new FormData(); fd.append('email',em); fd.append('_subject','Mailing list sign-up');
      msg.textContent='Sending...';
      fetch(ep,{method:'POST',body:fd,headers:{'Accept':'application/json'}}).then(function(r){
        msg.textContent=r.ok?'Thanks, you are on the list.':'Sorry, that did not go through. Please email '+f.getAttribute('data-email')+'.';
        if(r.ok) f.reset();
      }).catch(function(){msg.textContent='Sorry, that did not go through. Please email '+f.getAttribute('data-email')+'.';});
    } else {
      location.href='mailto:'+f.getAttribute('data-email')+'?subject='+encodeURIComponent('Mailing list sign-up')+'&body='+encodeURIComponent('Please add '+em+' to the PTT Solutions mailing list.');
      msg.textContent='Your email app should open to confirm. If it does not, email '+f.getAttribute('data-email')+' to join.';
    }
  });
})();

/* Carousel arrows */
(function(){
  var t=document.querySelector('[data-track]'); if(!t) return;
  Array.prototype.forEach.call(document.querySelectorAll('[data-scroll]'),function(b){
    b.addEventListener('click',function(){
      var s=t.querySelector('.x-slide'); var w=s?s.getBoundingClientRect().width+16:320;
      t.scrollBy({left:w*parseInt(b.getAttribute('data-scroll'),10),behavior:'smooth'});
    });
  });
  t.addEventListener('keydown',function(e){
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();var s=t.querySelector('.x-slide');var w=s?s.getBoundingClientRect().width+16:320;t.scrollBy({left:e.key==='ArrowRight'?w:-w,behavior:'smooth'});}
  });
})();

/* Fallback for product photos that fail to load */
(function(){
  Array.prototype.forEach.call(document.querySelectorAll('.x-prod-img img,.x-panel-prod img'),function(img){
    function fail(){img.parentNode.classList.add('noimg');}
    img.addEventListener('error',fail);
    if(img.complete&&img.naturalWidth===0&&img.getAttribute('src'))fail();
    if(!img.getAttribute('src'))fail();
  });
})();
