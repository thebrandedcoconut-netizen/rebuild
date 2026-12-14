(function(){
  // soft palm-leaf shadow on green, brown and yellow sections, alternating sides
  (function(){
    var kinds = {'rgb(52, 73, 47)': 'green', 'rgb(46, 36, 26)': 'brown', 'rgb(241, 214, 135)': 'yellow'};
    var minW = Math.min(500, innerWidth * 0.85), n = location.pathname.length % 2;
    document.querySelectorAll('section, footer, div').forEach(function(el){
      if (el.className === 'tbc-shade' || el.closest('header') || el.querySelector(':scope > .tbc-shade')) return;
      var tag = el.tagName;
      if (tag === 'A' || tag === 'BUTTON' || tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA' || tag === 'FORM') return;
      var cs = getComputedStyle(el), kind = kinds[cs.backgroundColor];
      if (cs.backgroundImage.indexOf('linear-gradient(rgb(52, 73, 47)') === 0) kind = 'green';
      else if (cs.backgroundImage !== 'none') kind = null;
      if (!kind) return;
      var r = el.getBoundingClientRect();
      if (r.width < minW || r.height < 150) return;
      if (cs.position === 'static') el.style.position = 'relative';
      el.style.isolation = 'isolate';
      var d = document.createElement('div');
      d.className = 'tbc-shade ' + kind + (n++ % 2 ? ' left' : '');
      d.setAttribute('aria-hidden', 'true');
      el.insertBefore(d, el.firstChild);
    });
  })();
  // same-page links scroll without adding #section to the address bar
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var id = decodeURIComponent(a.getAttribute('href').slice(1));
    var el = id ? document.getElementById(id) : null;
    if (!el) return;
    e.preventDefault();
    el.scrollIntoView({behavior: 'smooth', block: 'start'});
  });
  // /get-a-quote/ opens the contact page at the form
  if (location.pathname.indexOf('/get-a-quote') === 0 && !location.hash) {
    var qf = document.getElementById('quote-form');
    if (qf) window.addEventListener('load', function(){ qf.scrollIntoView({block: 'start'}); });
  }
  // mobile menu button
  var hdr = document.querySelector('header'), nav = hdr && hdr.querySelector('nav');
  if (nav) {
    nav.id = 'tbc-nav';
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'tbc-burger';
    b.setAttribute('aria-label', 'Menu'); b.setAttribute('aria-controls', 'tbc-nav'); b.setAttribute('aria-expanded', 'false');
    b.innerHTML = '<span></span><span></span><span></span>';
    nav.parentNode.appendChild(b);
    function setOpen(on){ hdr.classList.toggle('tbc-open', on); b.setAttribute('aria-expanded', on ? 'true' : 'false'); }
    b.addEventListener('click', function(){ setOpen(!hdr.classList.contains('tbc-open')); });
    nav.addEventListener('click', function(e){ if (e.target.closest('a')) setOpen(false); });
    document.addEventListener('keydown', function(e){ if (e.key === 'Escape') setOpen(false); });
  }
  // form status message after Formspark redirects back with ?sent=1 or ?error=1
  var q = new URLSearchParams(location.search);
  if (q.has('sent') || q.has('error')) {
    var f = document.getElementById('quote-form');
    if (f) {
      var p = document.createElement('p');
      p.className = 'tbc-note ' + (q.has('sent') ? 'ok' : 'err');
      p.setAttribute('role', 'status');
      p.textContent = q.has('sent')
        ? "Thanks, your enquiry has been sent. We'll reply within 1 to 2 business days."
        : "Sorry, something went wrong sending your enquiry. Please email " + "events@thebrandedcoconut.com.au" + " or call +61 489 239 182.";
      f.insertBefore(p, f.firstChild);
      f.scrollIntoView({block: 'start'});
    }
  }
  // Contact page: show the fields for the chosen reason and send to the matching inbox
  var reason = document.querySelector('#quote-form select[name="contact_reason"]');  // contact page and home page
  if (reason) {
    var form = reason.form, routes = {"I have an event": ["event", "Ch90BG2fM"], "I want to sell your product": ["resale", "7VTcqVlJq"], "General Enquiry": ["", "5a7GIhuMu"]};
    var subject = form.querySelector('input[name="_email.subject"]');
    function sync(){
      var r = routes[reason.value] || ['', routes['General Enquiry'][1]];
      form.querySelectorAll('[data-section]').forEach(function(el){
        var on = el.getAttribute('data-section') === r[0];
        el.hidden = !on;
        el.querySelectorAll('input,select,textarea').forEach(function(i){ i.disabled = !on; });
      });
      form.action = 'https://submit-form.com/' + r[1];
      var name = (form.querySelector('input[name="form_name"]') || {}).value || 'Website';
      if (subject) subject.value = 'New enquiry: ' + name + (reason.value ? ' (' + reason.value + ')' : '');
    }
    reason.addEventListener('change', sync); sync();
  }
  // FAQ search
  var s = document.querySelector('form[role="search"]');
  if (s) {
    var input = s.querySelector('input[type="search"]');
    var groups = document.querySelectorAll('#faqs [id]');
    var empty = document.createElement('p');
    empty.className = 'tbc-empty'; empty.textContent = 'No questions match your search.';
    var host = document.getElementById('faqs'); if (host) host.appendChild(empty);
    function run(){
      var t = input.value.trim().toLowerCase(), hits = 0;
      document.querySelectorAll('#faqs details').forEach(function(d){
        var m = !t || d.textContent.toLowerCase().indexOf(t) > -1;
        d.style.display = m ? '' : 'none'; if (m) hits++;
        if (t && m) d.open = true;
      });
      groups.forEach(function(g){
        if (!g.querySelector('details')) return;
        var any = Array.prototype.some.call(g.querySelectorAll('details'), function(d){ return d.style.display !== 'none'; });
        g.style.display = any ? '' : 'none';
      });
      empty.style.display = hits ? 'none' : 'block';
    }
    s.addEventListener('submit', function(e){ e.preventDefault(); run(); if (host) host.scrollIntoView({block:'start'}); });
    input.addEventListener('input', run);
  }
})();
