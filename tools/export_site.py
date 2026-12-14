#!/usr/bin/env python3
"""Export the design artboards (design/*.dc.html) to a static website in site/.

Usage:  python3 tools/export_site.py
Upload everything inside site/ to Hostinger's public_html folder.
"""
import os, re, shutil, json
from bs4 import BeautifulSoup
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "design")
OUT = os.path.join(ROOT, "site")
IMG_SRC = os.path.join(ROOT, "tools", "images")
DOMAIN = "https://thebrandedcoconut.com.au"
EMAIL = "events@thebrandedcoconut.com.au"

# artboard -> (url path, <title>, meta description)
PAGES = {
    "DirectionC2.dc.html": ("/", "The Branded Coconut | Custom Branded Fresh Coconuts, Sydney",
        "Fresh young coconuts engraved with your logo, names or message. Delivered to hotels, restaurants and events across Sydney, Wollongong and Newcastle."),
    "Events.dc.html": ("/events/", "Branded Coconuts for Events | The Branded Coconut",
        "Custom engraved coconuts for weddings, corporate events, brand activations and parties in Sydney. Request a quote for your event."),
    "Resale.dc.html": ("/resale/", "Young Coconuts for Resale | The Branded Coconut",
        "Fresh young coconuts supplied to hotels, restaurants, cafes and bars in Sydney, Wollongong and Newcastle, with optional custom branding."),
    "About.dc.html": ("/about/", "About Us | The Branded Coconut",
        "Get to know The Branded Coconut: fresh, diamond-cut young coconuts with custom branding for Sydney's hospitality and events industry."),
    "Blog.dc.html": ("/blog/", "The Coconut Journal | The Branded Coconut",
        "Tips, facts and inspiration about fresh coconuts for hotels, restaurants, cafes and event planners."),
    "BlogIsCoconutANut.dc.html": ("/is-coconut-a-nut/", "Is Coconut a Nut, Fruit, or Seed? The Real Answer | The Branded Coconut",
        "Is coconut a nut or a fruit? Discover the science-backed answer, allergy facts, and nutrition breakdown in our full guide."),
    "Contact.dc.html": ("/contact/", "Contact Us | The Branded Coconut",
        "Get in touch about event branding, ongoing coconut supply or a general enquiry. Call +61 489 239 182 or email events@thebrandedcoconut.com.au."),
    "FAQ.dc.html": ("/faq/", "Coconut FAQs | The Branded Coconut",
        "Answers about coconuts, coconut water, sourcing, storage, serving, branding and delivery."),
    "Privacy.dc.html": ("/privacy/", "Privacy Policy | The Branded Coconut",
        "How The Branded Coconut collects, uses and protects your personal information."),
    "Terms.dc.html": ("/terms/", "Terms & Conditions | The Branded Coconut",
        "Terms and conditions for orders, payment, delivery and branding with The Branded Coconut."),
}

IMAGES = {
    "5ec5a5004fdd810bd7819ec657d45dde": "sydney-harbour-branded-coconuts.jpg",
    "9724abec718cfe575d1609898bea8bdb": "poolside-fresh-coconut.jpg",
    "69ea06f722ae85d8059db14b2bbbec07": "hotel-branded-coconut.jpg",
    "6234b0c62300ae4f81581b1625d53bfd": "wedding-engraved-coconuts.jpg",
    "05dc42c460b9ca905d6ada9c57230663": "coconut-bar.jpg",
    "7e71d31007d928b0d3354a48ba62ecc6": "palm-logo-coconut.jpg",
    "d70b33b67d790f8611deabc561782958": "wedding-couple-coconuts.jpg",
    "a4b730aecb5c5d8f2290374ca715f652": "brand-launch-coconuts.jpg",
    "727b49fce30dec62474e936500ce8068": "branded-coconut-on-sand.jpg",
    "8115fdd3b18bc8baf018b77f7ccfe36b": "engraved-coconut-in-hand.jpg",
    "b4b60c9fa4dc8f21d242dd19682db4db": "logo.jpg",
    "2bc0047145407453f09efb6b48f67dbc": "is-coconut-a-nut.jpg",
    "1dd02cfe4a1669156cfc27b501ad805c": "green-coconuts.jpg",
    "1e62302f9f2513ed60441da1b5c77f08": "young-coconuts-vs-mature.jpg",
}

# old WordPress URLs that should permanently point at a new page
REDIRECTS = {
    "/about-the-branded-coconut/": "/about/",
    "/contact-us/": "/contact/",
    "/faqs/": "/faq/",
    "/fresh-coconuts-for-events/": "/events/",
    "/young-coconuts-for-resale/": "/resale/",
    "/home/": "/",
    "/privacy-policy/": "/privacy/",
    "/terms-and-conditions/": "/terms/",
    "/young-coconuts-vs-mature-coconuts/": "/blog/",
}

# Formspark form endpoints (dashboard.formspark.io) per page. Notification recipients are set in Formspark.
FORMSPARK = {
    "/": "5a7GIhuMu",          # home uses the contact form (Website - Home quote jwk1oYBuR is unused)
    "/events/": "Ch90BG2fM",   # Website - Events quote -> events@
    "/resale/": "7VTcqVlJq",   # Website - Resale enquiry -> sales@
    "/contact/": "5a7GIhuMu",  # Website - Contact (general) -> events@
}
# Contact page: the "Contact reason" dropdown picks which Formspark form (and inbox) gets the enquiry
CONTACT_ROUTES = {
    "I have an event": ("event", FORMSPARK["/events/"]),
    "I want to sell your product": ("resale", FORMSPARK["/resale/"]),
    "General Enquiry": ("", FORMSPARK["/contact/"]),
}

SITE_CSS = """html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
*,*::before,*::after{box-sizing:border-box}
body{-webkit-font-smoothing:antialiased}
img{max-width:100%}
header nav a[aria-current]{text-decoration:underline;text-underline-offset:6px}
[hidden]{display:none!important}
.tbc-hp{position:absolute!important;left:-9999px!important;width:1px;height:1px;overflow:hidden}
.tbc-note{grid-column:1/-1;margin:0;padding:14px 18px;border-radius:14px;font-size:15px}
.tbc-note.ok{background:#E3EBDD;color:#2E3F2A}.tbc-note.err{background:#F6E1D7;color:#7A2E14}
.tbc-burger{display:none}
.tbc-shade{position:absolute;inset:0;z-index:-1;overflow:hidden;pointer-events:none;border-radius:inherit}
.tbc-shade::before{content:"";position:absolute;top:0;right:0;width:min(75%,1000px);height:min(100%,750px);background:url(/assets/img/leaf-shadow.webp) right top/contain no-repeat;-webkit-mask-image:linear-gradient(transparent,#000 110px);mask-image:linear-gradient(transparent,#000 110px)}
.tbc-shade.left::before{right:auto;left:0;transform:scaleX(-1)}
.tbc-shade.green::before{opacity:.7}.tbc-shade.brown::before{opacity:.95}.tbc-shade.yellow::before{opacity:.2}
@media (max-width: 760px){.tbc-shade::before{width:100%;height:min(100%,420px)}}
[id]{scroll-margin-top:96px}
@media (max-width: 760px){[id]{scroll-margin-top:66px}}
.tbc-empty{display:none;margin:24px 0 0;text-align:center;font-size:17px}
@media (max-width: 760px){
 header>div{padding:8px 14px!important;justify-content:flex-start!important;flex-wrap:wrap!important;gap:0 8px!important}
 header>div>a[aria-label] img{width:38px!important;height:38px!important}
 header>div>a[aria-label]{gap:8px!important}
 header>div>a[aria-label] span{font-size:15px!important}
 header>div>a.cy{margin-left:auto;min-height:38px!important;padding:0 10px!important;font-size:11px!important;letter-spacing:.05em!important}
 .tbc-burger{display:inline-flex;flex-direction:column;justify-content:center;align-items:center;gap:5px;width:40px;height:38px;padding:0;border:1.5px solid rgba(251,248,239,.55);border-radius:6px;background:none;cursor:pointer}
 .tbc-burger span{display:block;width:18px;height:1.5px;background:#FBF8EF;transition:transform .25s,opacity .25s}
 header.tbc-open .tbc-burger span:nth-child(1){transform:translateY(6.5px) rotate(45deg)}
 header.tbc-open .tbc-burger span:nth-child(2){opacity:0}
 header.tbc-open .tbc-burger span:nth-child(3){transform:translateY(-6.5px) rotate(-45deg)}
 header nav{display:none!important;order:3;flex:1 1 100%!important;flex-direction:column;align-items:stretch;gap:0!important;margin-top:8px;font-size:13px!important}
 header.tbc-open nav{display:flex!important}
 header nav a{padding:14px 0!important;border-top:1px solid rgba(251,248,239,.14)}
}
@media (max-width: 370px){header>div>a[aria-label] span{display:none}}
"""

SITE_JS = """(function(){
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
        : "Sorry, something went wrong sending your enquiry. Please email " + "__TO__" + " or call +61 489 239 182.";
      f.insertBefore(p, f.firstChild);
      f.scrollIntoView({block: 'start'});
    }
  }
  // Contact page: show the fields for the chosen reason and send to the matching inbox
  var reason = document.querySelector('#quote-form select[name="contact_reason"]');  // contact page and home page
  if (reason) {
    var form = reason.form, routes = __ROUTES__;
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
""".replace("__TO__", EMAIL).replace("__ROUTES__", json.dumps({k: list(v) for k, v in CONTACT_ROUTES.items()}))



def page_url(fname):
    return PAGES[fname][0]


def rewrite_links(html):
    def repl(m):
        target, frag = m.group(2), m.group(3) or ""
        if target not in PAGES:
            return m.group(0)
        return f'{m.group(1)}"{page_url(target)}{frag}"'
    html = re.sub(r'(href=)"(?:\./)?([A-Za-z0-9]+\.dc\.html)(#[^"]*)?"', repl, html)
    html = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: "/assets/img/" + IMAGES[m.group(1)], html)
    return html


def slug(t):
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:40]


def fix_forms(soup, title, path):
    if path == "/":
        title = "Home page"
    for i, form in enumerate(soup.find_all("form")):
        if form.get("role") == "search":
            continue
        form["action"] = "https://submit-form.com/" + FORMSPARK[path]
        form["method"] = "post"
        form["id"] = "quote-form"
        used = set()
        for el in form.find_all(["input", "select", "textarea"]):
            if el.get("name"):
                continue
            lab = el.find_parent("label")
            text = ""
            if lab:
                s = lab.find(string=True, recursive=False)
                text = (s or "").strip() or lab.get_text(" ", strip=True)
            n = slug(text) or el.name
            if el.get("type") == "email":
                n = "email"
            base, k = n, 2
            while n in used:
                n = f"{base}_{k}"; k += 1
            used.add(n)
            el["name"] = n
        # contact page: tag the event / resale field groups so site.js can show the right one
        section = ""
        for el in form.find_all(["p", "label"], recursive=False):
            if el.name == "p":
                t = el.get_text(" ", strip=True).lower()
                section = "event" if "event" in t else "resale" if "sell" in t else ""
            if section:
                el["data-section"] = section
        page = DOMAIN + path
        fields = [("form_name", title), ("_email.subject", "New enquiry: " + title),
                  ("_email.from", "The Branded Coconut website"),
                  ("_redirect", page + "?sent=1"), ("_error", page + "?error=1"),
                  ("_append", "false")]
        hp = soup.new_tag("label", attrs={"class": "tbc-hp", "aria-hidden": "true"})
        hp.string = "Leave this empty "
        hp.append(soup.new_tag("input", attrs={"type": "text", "name": "_honeypot", "tabindex": "-1", "autocomplete": "off"}))
        form.insert(0, hp)
        for n, v in reversed(fields):
            form.insert(0, soup.new_tag("input", attrs={"type": "hidden", "name": n, "value": v}))


def lazy_images(soup):
    top = soup.find(id="top") or soup.find("section")
    for im in soup.find_all("img"):
        im["decoding"] = "async"
        if im.find_parent("header") or (top and top in im.parents and not im.find_parent(attrs={"aria-hidden": "true"})):
            continue
        im["loading"] = "lazy"


def asset_version():
    import hashlib
    return hashlib.md5((SITE_CSS + SITE_JS).encode()).hexdigest()[:8]


def build_page(fname, path, title, desc, helmet, body, extra_head=""):
    url = DOMAIN + path
    og_img = DOMAIN + "/assets/img/sydney-harbour-branded-coconuts.jpg"
    if "coconut-a-nut" in path:
        og_img = DOMAIN + "/assets/img/is-coconut-a-nut.jpg"
    elif "young-coconuts" in path:
        og_img = DOMAIN + "/assets/img/young-coconuts-vs-mature.jpg"
    esc = lambda s: s.replace("&", "&amp;").replace('"', "&quot;")
    head = f'''<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The Branded Coconut">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#34492F">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/Quicksand.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/BodoniModa.woff2" as="font" type="font/woff2" crossorigin>
<style>{FONTS_CSS}{SITE_CSS}</style>
{strip_google_fonts(helmet).strip()}
{extra_head}</head>
<body>
{body.strip()}
<script src="/assets/site.js?v={asset_version()}" defer></script>
</body>
</html>
'''
    return head


FONTS_CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "fonts.css")).read()


def strip_google_fonts(helmet):
    return re.sub(r'<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>\s*', '', helmet)


IMG_WIDTHS = [240, 360, 480, 720, 960, 1280, 1600, 1920]
IMG_SIZES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "img_sizes.json")))


def make_webps(name):
    im = Image.open(os.path.join(IMG_SRC, name)).convert("RGB")
    base = name.rsplit(".", 1)[0]
    widths = [w for w in IMG_WIDTHS if w < im.width] + [im.width]
    for w in widths:
        h = round(im.height * w / im.width)
        im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, "assets", "img", f"{base}-{w}.webp"), "WEBP", quality=74, method=6)
    return widths, im.width, im.height


def responsive_images(html, page, variants):
    sizes_for = IMG_SIZES if page + "|0" in IMG_SIZES else {}
    key_page = page if sizes_for else "/contact/"
    count = [0]

    def need(m, ow, oh):  # CSS px of image width actually needed, allowing for object-fit: cover
        w, h, cover = m
        return round(max(w, h * ow / oh)) if cover and h else w

    def sub(m):
        tag, name = m.group(0), m.group(1)
        n = count[0]
        count[0] += 1
        if name not in variants:
            return tag
        widths, ow, oh = variants[name]
        base = name.rsplit(".", 1)[0]
        sz = IMG_SIZES.get(f"{key_page}|{n}") or {"1440": [720, 0, 0], "390": [350, 0, 0]}
        d, mob = need(sz["1440"], ow, oh), need(sz["390"], ow, oh)
        desk = "100vw" if d >= 1300 else f"{max(d, 1)}px"
        sizes = f"(max-width: 760px) {max(1, round(mob / 390 * 100))}vw, {desk}"
        srcset = ", ".join(f"/assets/img/{base}-{w}.webp {w}w" for w in widths)
        fallback = min(widths, key=lambda w: abs(w - 960))
        return tag.replace(f'src="/assets/img/{name}"', f'src="/assets/img/{base}-{fallback}.webp" srcset="{srcset}" sizes="{sizes}"')
    return re.sub(r'<img [^>]*src="/assets/img/([\w-]+\.jpg)"[^>]*>', sub, html)


def split_dc(src):
    h = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
    b = re.search(r"</helmet>(.*?)</x-dc>", src, re.S).group(1)
    return h, b


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets", "img"))
    variants = {}
    for f in IMAGES.values():
        variants[f] = make_webps(f)
    shutil.copy(os.path.join(IMG_SRC, "leaf-shadow.webp"), os.path.join(OUT, "assets", "img", "leaf-shadow.webp"))
    for f in ("sydney-harbour-branded-coconuts.jpg", "is-coconut-a-nut.jpg", "logo.jpg"):  # og:image, JSON-LD
        shutil.copy(os.path.join(IMG_SRC, f), os.path.join(OUT, "assets", "img", f))
    shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"), os.path.join(OUT, "assets", "fonts"),
                    ignore=shutil.ignore_patterns("*.css"))
    logo = Image.open(os.path.join(IMG_SRC, "logo.jpg")).convert("RGB")
    logo.resize((64, 64), Image.LANCZOS).save(os.path.join(OUT, "favicon.png"))
    logo.resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, "apple-touch-icon.png"))
    open(os.path.join(OUT, "assets", "site.css"), "w").write(SITE_CSS)
    open(os.path.join(OUT, "assets", "site.js"), "w").write(SITE_JS)
    # files copied to the site root as-is (e.g. Google Search Console verification)
    static = os.path.join(ROOT, "tools", "static")
    for f in os.listdir(static):
        shutil.copy(os.path.join(static, f), os.path.join(OUT, f))

    org = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": "The Branded Coconut",
           "url": DOMAIN + "/", "image": DOMAIN + "/assets/img/logo.jpg", "email": EMAIL, "telephone": "+61 489 239 182",
           "areaServed": ["Sydney", "Wollongong", "Newcastle"], "sameAs": ["https://www.instagram.com/thebrandedcoconut/"]}
    ld = '<script type="application/ld+json">' + json.dumps(org) + '</script>\n'

    contact_helmet = contact_body = None
    for fname, (path, title, desc) in PAGES.items():
        helmet, body = split_dc(open(os.path.join(SRC, fname)).read())
        helmet, body = rewrite_links(helmet), rewrite_links(body)
        soup = BeautifulSoup(body, "html.parser")
        fix_forms(soup, title.split(" | ")[0], path)
        lazy_images(soup)
        body = str(soup)
        html = build_page(fname, path, title, desc, helmet, body, ld if path == "/" else "")
        d = os.path.join(OUT, path.strip("/"))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(html)
        if fname == "Contact.dc.html":
            contact_helmet, contact_body = helmet, body

    # 404 page: Contact page's header and footer around a short message
    soup = BeautifulSoup(contact_body, "html.parser")
    header = str(soup.find("header"))
    foot_start = contact_body.rfind('<div aria-hidden="true" style="position: relative; z-index: 1; margin: -1px 0;')
    footer = contact_body[foot_start:]
    msg = '''<section style="background: #FBF8EF; padding: 140px 24px 160px; text-align: center">
<p style="margin: 0 0 18px; font-size: 14px; letter-spacing: 0.32em; text-transform: uppercase; color: #4E6A47">Page not found</p>
<h1 style="margin: 0 0 22px; font-family: 'Bodoni Moda', serif; font-weight: 400; font-size: clamp(44px, 6vw, 88px); line-height: 1; color: #2E241A">This coconut has <i style="color: #4E6A47">rolled away.</i></h1>
<p style="margin: 0 auto 36px; max-width: 520px; font-size: 19px; line-height: 1.6">The page you were looking for has moved or no longer exists.</p>
<a class="cp" href="/" style="display: inline-flex; align-items: center; min-height: 56px; padding: 0 32px; border-radius: 6px; background: #4E6A47; color: #FBF8EF; font-size: 14px; letter-spacing: 0.14em; text-transform: uppercase; text-decoration: none">Back to home</a>
</section>'''
    footer = re.sub(r'^<div aria-hidden="true" style="position: relative; z-index: 1; margin: -1px 0; background: linear-gradient\(#[0-9A-Fa-f]{6}', '<div aria-hidden="true" style="position: relative; z-index: 1; margin: -1px 0; background: linear-gradient(#FBF8EF', footer)
    header = header.replace('href="#quote-form"', 'href="/contact/#quote-form"').replace(' aria-current="page"', "").replace("color: #F1D687; text-decoration: none; padding: 12px 0\">Contact", "color: #FBF8EF; text-decoration: none; padding: 12px 0\">Contact")
    html = build_page("404", "/404.html", "Page not found | The Branded Coconut", "This page could not be found.", contact_helmet, header + msg + footer)
    html = html.replace('<link rel="canonical" href="https://thebrandedcoconut.com.au/404.html">\n', '<meta name="robots" content="noindex">\n')
    open(os.path.join(OUT, "404.html"), "w").write(html)

    # /get-a-quote/ shows the contact page and scrolls to its form (canonical stays /contact/)
    d = os.path.join(OUT, "get-a-quote")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(open(os.path.join(OUT, "contact", "index.html")).read())
    # quote links on other pages go to the clean /get-a-quote/ URL
    for root, _, files in os.walk(OUT):
        for fn in files:
            if fn.endswith(".html"):
                fp = os.path.join(root, fn)
                h = open(fp).read()
                h2 = h.replace('href="/contact/#quote-form"', 'href="/get-a-quote/"').replace('href="/#enquire-c2"', 'href="/get-a-quote/"')
                rel = os.path.relpath(root, OUT)
                page = "/404.html" if fn == "404.html" else ("/" if rel == "." else "/" + rel + "/")
                h2 = responsive_images(h2, page, variants)
                if h2 != h:
                    open(fp, "w").write(h2)

    # sitemap + robots
    urls = "".join(f"<url><loc>{DOMAIN}{p}</loc></url>\n" for p, _, _ in PAGES.values())
    open(os.path.join(OUT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")

    # .htaccess
    redir = "\n".join(f"RewriteRule ^{old.strip('/')}/?$ {new} [R=301,L]" for old, new in REDIRECTS.items())
    open(os.path.join(OUT, ".htaccess"), "w").write(f"""# The Branded Coconut static site
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html

<IfModule mod_rewrite.c>
RewriteEngine On
# force https and the bare domain
RewriteCond %{{HTTPS}} off [OR]
RewriteCond %{{HTTP_HOST}} ^www\\. [NC]
RewriteRule ^ https://thebrandedcoconut.com.au%{{REQUEST_URI}} [R=301,L]

# old WordPress pages
{redir}
RewriteRule ^category/ /blog/ [R=301,L]
RewriteRule ^(feed|comments/feed)/?$ /blog/ [R=301,L]
RewriteRule ^(sitemap_index|wp-sitemap|page-sitemap|post-sitemap|category-sitemap)\\.xml$ /sitemap.xml [R=301,L]
RewriteRule ^(wp-admin|wp-login\\.php|wp-content|wp-includes|xmlrpc\\.php) - [R=410,L]

# add a trailing slash to page URLs
RewriteCond %{{REQUEST_FILENAME}} !-f
RewriteCond %{{REQUEST_URI}} !/$
RewriteCond %{{REQUEST_FILENAME}}/ -d
RewriteRule ^(.*)$ /$1/ [R=301,L]
</IfModule>

<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml application/xml
</IfModule>

<IfModule mod_mime.c>
AddType font/woff2 .woff2
AddType image/webp .webp
</IfModule>

<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType image/jpeg "access plus 1 year"
ExpiresByType image/png "access plus 1 year"
ExpiresByType image/webp "access plus 1 year"
ExpiresByType font/woff2 "access plus 1 year"
ExpiresByType text/css "access plus 1 week"
ExpiresByType application/javascript "access plus 1 week"
ExpiresByType text/html "access plus 0 seconds"
</IfModule>
""")
    print("Built", len(PAGES), "pages into", OUT)


if __name__ == "__main__":
    main()
