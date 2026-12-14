(function(){
  // form status message after send.php redirects back with ?sent=1 or ?error=1
  var q = new URLSearchParams(location.search);
  if (q.has('sent') || q.has('error')) {
    var f = document.querySelector('form[action="/send.php"]');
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
