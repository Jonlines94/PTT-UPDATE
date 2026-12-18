#!/usr/bin/env python3
"""Static site generator for PTT Solutions.

    python3 build.py                       # staging build (noindex) for GitHub Pages
    SITE_URL=https://www.pttsolutions.co.uk FORM_ENDPOINT=https://formspree.io/f/xxxx python3 build.py

Writes plain HTML into the repo root. Content lives in content/site.py and data/products.json.
"""
import html, json, os, shutil, sys, importlib.util
from datetime import date
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("site_content", os.path.join(ROOT, "content", "site.py"))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)

SITE_URL = os.environ.get("SITE_URL", "https://jonlines94.github.io/PTT-UPDATE").rstrip("/")
FORM_ENDPOINT = os.environ.get("FORM_ENDPOINT", "")
STAGING = "github.io" in SITE_URL or os.environ.get("NOINDEX") == "1"
BASEPATH = (urlparse(SITE_URL).path.rstrip("/") + "/")
CO = C.COMPANY
VAT = 1.2

try:
    REVIEWS = json.load(open(os.path.join(ROOT, "data", "reviews.json"), encoding="utf-8"))
except FileNotFoundError:
    REVIEWS = []
PRODUCTS = json.load(open(os.path.join(ROOT, "data", "products.json"), encoding="utf-8"))
BY_SLUG = {p["slug"]: p for p in PRODUCTS}
CAT = {c[0]: c for c in C.CATEGORIES}
IND = {i["slug"]: i for i in C.INDUSTRIES}
SVC = {s["slug"]: s for s in C.SERVICES}
for i in C.INDUSTRIES:
    for s in i["products"]:
        assert s in BY_SLUG, f"unknown product {s} in {i['slug']}"
    for s in i["services"]:
        assert s in SVC, f"unknown service {s}"
    for c in i["cats"]:
        assert c in CAT, f"unknown category {c}"

PAGES = []  # (url path, priority)

def esc(s): return html.escape(str(s), quote=True)
def money(n):
    return f"£{n:,.2f}".replace(".00", "")
def inc(n): return f"£{n*VAT:,.2f}"

ICONS = {
 "radio": '<rect x="6" y="9" width="12" height="12" rx="2"/><path d="M10 9l4-6M9 13h6M9 17h6"/>',
 "signal": '<path d="M5 12a10 10 0 0 1 14 0M8 15a6 6 0 0 1 8 0"/><circle cx="12" cy="18" r="1"/>',
 "check": '<path d="M5 12l4 4 10-10"/>',
 "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "anchor": '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M8 11h8M5 14a7 7 0 0 0 14 0"/>',
 "vehicle": '<path d="M3 16v-5l2-5h14l2 5v5M3 16h18M3 16v2M21 16v2"/><circle cx="7.5" cy="16" r="1.4"/><circle cx="16.5" cy="16" r="1.4"/>',
 "repeater": '<path d="M12 21V9M8 21h8"/><circle cx="12" cy="7" r="2"/><path d="M7 4a7 7 0 0 0 0 6M17 4a7 7 0 0 1 0 6"/>',
 "earpiece": '<path d="M8 10a4 4 0 1 1 8 0c0 3-3 3-3 6a3 3 0 0 1-6 1"/>',
 "battery": '<rect x="3" y="8" width="16" height="9" rx="2"/><path d="M21 11v3M7 12h4"/>',
 "accessory": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
 "advice": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8"/>',
 "design": '<path d="M4 20l4-1 11-11-3-3L5 16z"/>',
 "programming": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13 6l-2 12"/>',
 "install": '<path d="M14 6a4 4 0 0 0-5 5L3 17l4 4 6-6a4 4 0 0 0 5-5l-3 3-3-1-1-3z"/>',
 "hire": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5h8v2M3 13h18"/>',
 "support": '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="6" rx="1"/><rect x="17" y="14" width="4" height="6" rx="1"/>',
 "hardhat": '<path d="M3 18h18M5 18a7 7 0 0 1 14 0M12 6v6"/>',
 "bag": '<path d="M5 8h14l-1 12H6zM9 8V6a3 3 0 0 1 6 0v2"/>',
 "bell": '<path d="M6 17v-6a6 6 0 0 1 12 0v6l2 2H4zM10 21h4"/>',
 "boxes": '<path d="M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8"/>',
 "ticket": '<path d="M3 9V6h18v3a3 3 0 0 0 0 6v3H3v-3a3 3 0 0 0 0-6zM14 6v12"/>',
 "cap": '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 2 9 2 12 0v-5"/>',
 "factory": '<path d="M3 21V10l6 4v-4l6 4V6h6v15zM7 21v-3M12 21v-3M17 21v-3"/>',
 "building": '<rect x="5" y="3" width="14" height="18"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "close": '<path d="M6 6l12 12M18 6L6 18"/>',
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
 "pin": '<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "list": '<path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/>',
 "chevron": '<path d="M6 9l6 6 6-6"/>',
}
def icon(n, cls=""):
    return f'<svg class="icon {cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[n]}</svg>'

def jld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"

def rel(depth): return "../" * depth

# ----------------------------------------------------------------------------------- layout
def nav_html(r):
    shop_items = "".join(f'<a href="{r}shop/{c[0]}/">{icon(c[2])}{esc(c[1])}</a>' for c in C.CATEGORIES)
    svc_items = "".join(f'<a href="{r}services/{s["slug"]}/">{icon(s["icon"])}{esc(s["name"])}</a>' for s in C.SERVICES)
    ind_items = "".join(f'<a href="{r}industries/{i["slug"]}/">{icon(i["icon"])}{esc(i["name"])}</a>' for i in C.INDUSTRIES)
    def menu(label, items, cls="", allhref=None, alllabel=None):
        head = f'<a href="{allhref}">{icon("arrow")}{alllabel}</a>' if allhref else ""
        return (f'<li class="has-menu"><button class="nav-btn" type="button" aria-expanded="false">{label}{icon("chevron")}</button>'
                f'<div class="menu {cls}">{head}{items}</div></li>')
    return f'''<nav class="main" id="mainnav" aria-label="Main">
<button class="nav-close" type="button" aria-label="Close menu">{icon("close")}</button>
<ul>
{menu("Shop", shop_items, "", f"{r}shop/", "All products")}
{menu("Solutions", svc_items, "", f"{r}services/", "All services")}
{menu("Industries", ind_items, "two-col", f"{r}industries/", "All industries")}
<li><a href="{r}about/">About</a></li>
<li><a href="{r}contact/">Contact</a></li>
</ul></nav>'''

def footer_html(r):
    cats = "".join(f'<li><a href="{r}shop/{c[0]}/">{esc(c[1])}</a></li>' for c in C.CATEGORIES[:8])
    inds = "".join(f'<li><a href="{r}industries/{i["slug"]}/">{esc(i["name"])}</a></li>' for i in C.INDUSTRIES)
    svcs = "".join(f'<li><a href="{r}services/{s["slug"]}/">{esc(s["name"])}</a></li>' for s in C.SERVICES)
    return f'''<footer class="site"><div class="wrap">
<div class="fgrid">
<div class="fbrand"><img src="{r}assets/img/logo.png" alt="PTT Solutions" width="148" height="50" loading="lazy">
<p>Independent supplier of professional two-way radio equipment, systems and services across the UK.</p>
<ul><li>{icon("phone")} <a href="tel:{CO["phone_tel"]}">{CO["phone"]}</a></li>
<li>{icon("mail")} <a href="mailto:{CO["email"]}">{CO["email"]}</a></li>
<li>{icon("pin")} {CO["street"]}, {CO["town"]}, {CO["county"]} {CO["postcode"]}</li>
<li>{icon("check")} Open {CO["hours_short"]}</li></ul></div>
<div><h2>Shop</h2><ul>{cats}<li><a href="{r}quote/">Your quote list</a></li></ul></div>
<div><h2>Services</h2><ul>{svcs}</ul></div>
<div><h2>Industries</h2><ul>{inds}</ul></div>
</div>
<div class="legal"><span>&copy; {date.today().year} {CO["name"]}. Registered company no. {CO["number"]}.</span>
<span><a href="{r}delivery/">Delivery, VAT &amp; returns</a> &middot; <a href="{r}faq/">FAQ</a> &middot; <a href="{r}privacy/">Privacy</a> &middot; <a href="{CO["terms"]}" rel="noopener" target="_blank">Shop terms</a></span></div>
</div></footer>'''

def layout(path, title, desc, body, *, depth=None, schema=None, og_image="assets/img/hero-man-radio.jpg", hero_preload=None, noindex=False, root_override=None, priority=0.6, in_sitemap=True):
    depth = path.count("/") if depth is None else depth
    r = root_override if root_override is not None else rel(depth)
    canon = SITE_URL + "/" + path
    robots = '<meta name="robots" content="noindex,nofollow">' if (STAGING or noindex) else '<meta name="robots" content="index,follow,max-image-preview:large">'
    sch = "".join(jld(s) for s in (schema or []))
    if in_sitemap and not noindex:
        PAGES.append((path, priority))
    cfg = json.dumps({"root": r, "endpoint": FORM_ENDPOINT, "phone": CO["phone"], "email": CO["email"]})
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{esc(canon)}">
<meta name="theme-color" content="#0d0d0f">
<meta property="og:type" content="website"><meta property="og:site_name" content="PTT Solutions">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}"><meta property="og:image" content="{SITE_URL}/{og_image}"><meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="{r}assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="64x64" href="{r}assets/img/favicon-64.png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
{f'<link rel="preload" as="image" href="{r}{hero_preload}" fetchpriority="high">' if hero_preload else ''}
<link rel="stylesheet" href="{r}assets/css/site.css">
<script>document.documentElement.className+=' js';window.PTT={cfg};</script>
<script src="{r}assets/js/site.js" defer></script>
{sch}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>Independent two-way radio specialists &middot; Open {CO["hours_short"]}</span>
<span class="tb-links"><a href="tel:{CO["phone_tel"]}">{CO["phone"]}</a><a href="mailto:{CO["email"]}">{CO["email"]}</a></span></div></div>
<header class="site"><div class="wrap">
<a class="brand" href="{r}" aria-label="PTT Solutions home"><img src="{r}assets/img/logo.png" alt="PTT Solutions" width="119" height="40"></a>
{nav_html(r)}
<div class="nav-actions">
<a class="quote-pill" href="{r}quote/" aria-label="Your quote list">{icon("list")}<span class="txt">Quote list</span><span class="count" hidden>0</span></a>
<a class="btn btn-primary btn-sm" href="{r}contact/">Speak to an expert</a>
<button class="burger" id="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mainnav">{icon("menu")}</button>
</div></div></header>
<div class="scrim" id="scrim"></div>
<main id="main">
{body}
</main>
{footer_html(r)}
</body>
</html>'''

def crumbs(r, trail):
    """trail: list of (label, href or None). Returns html + schema."""
    items = [("Home", r)] + trail
    li = "".join(f'<li>{"<a href=%s>%s</a>" % (chr(34)+h+chr(34), esc(l)) if h is not None and n < len(items)-1 else "<span aria-current=page>%s</span>" % esc(l)}</li>' for n, (l, h) in enumerate(items))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{li}</ol></nav>'

def crumb_schema(path, trail):
    items = [("Home", "")] + [(l, h) for l, h in trail]
    out = []
    for n, (l, _) in enumerate(items):
        # compute URL by walking path segments
        parts = path.strip("/").split("/") if path else []
        if n == 0: url = SITE_URL + "/"
        else: url = SITE_URL + "/" + "/".join(parts[:n]) + "/"
        out.append({"@type": "ListItem", "position": n+1, "name": l, "item": url})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": out}

def page_hero(r, trail, h1, lead, img=None, eyebrow=None, extra=""):
    bg = f'<div class="ph-bg" style="background-image:url({r}assets/img/{img})"></div>' if img else ""
    return f'''<div class="page-hero{" has-img" if img else ""}">{bg}<div class="wrap">
{crumbs(r, trail)}
{f'<span class="eyebrow">{esc(eyebrow)}</span>' if eyebrow else ''}
<h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p>{extra}</div></div>'''

# ----------------------------------------------------------------------------------- components
def faq_block(faqs):
    return '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs) + "</div>"

def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def price_html(p):
    return f'<span class="price">{"From " if p["from_price"] else ""}{money(p["price"])}<small>ex VAT</small></span>'

IMG_EXT = ("jpg", "jpeg", "png", "webp", "avif")
def pimg_src(p, r):
    """Local override assets/img/products/<slug>.<ext> wins, then the listed URL, else ''."""
    for e in IMG_EXT:
        if os.path.exists(os.path.join(ROOT, "assets", "img", "products", f"{p['slug']}.{e}")):
            return f"{r}assets/img/products/{p['slug']}.{e}"
    return p.get("image", "")

def pimg_abs(p):
    s = pimg_src(p, "")
    return s if s.startswith("http") else (f"{SITE_URL}/{s}" if s else "")

def img_tag(p, r, extra=""):
    src = pimg_src(p, r)
    if not src:
        return f'<span class="fallback" style="display:block">{icon("radio")}</span>'
    return f'<img src="{esc(src)}" alt="{esc(p["name"])}" {extra} width="500" height="500" referrerpolicy="no-referrer"><span class="fallback">{icon("radio")}</span>'

def pcard(p, r, compare=False):
    cats = " ".join(p["categories"])
    search = " ".join([p["name"], p["model"], p["brand"], p["blurb"]] + [CAT[c][1] for c in p["categories"] if c in CAT]).lower()
    pl = ("From " if p["from_price"] else "") + money(p["price"])
    href = f'{r}shop/{p["slug"]}/'
    badge = f'<span class="badge {p["tag"].lower()}">{esc(p["tag"])}</span>' if p.get("tag") else ""
    if p.get("demo"): badge = '<span class="badge sample">Sample listing</span>'
    cmp_ = f'<label class="cmp"><input type="checkbox" data-slug="{p["slug"]}"> Compare</label>' if compare else ""
    return f'''<article class="pcard" data-slug="{p["slug"]}" data-name="{esc(p["name"])}" data-title="{esc(p["name"])}" data-brand="{esc(p["brand"])}" data-cats="{cats}" data-price="{p["price"]}" data-pricelabel="{pl}" data-stock="{1 if p["in_stock"] else 0}" data-search="{esc(search)}" data-href="{href}" data-specs="{esc(json.dumps(p["specs"]))}">
<div class="pimg">{badge}{img_tag(p, r, 'loading="lazy"')}</div>
<div class="pbody"><span class="pbrand">{esc(p["brand"])}</span>
<h3><a href="{href}">{esc(p["name"])}</a></h3>
<p class="pblurb">{esc(p["blurb"])}</p>
<div class="pfoot">{price_html(p)}<br><span class="stock{'' if p["in_stock"] else ' out'}">{'In stock' if p["in_stock"] else 'Out of stock: ask for lead time'}</span>
<div class="pactions"><button class="btn btn-ghost btn-sm" type="button" data-quote-add data-slug="{p["slug"]}" data-name="{esc(p["name"])}">Add to quote</button></div>{cmp_}</div></div></article>'''

def tile(href, ic, h, p, go="Find out more"):
    return f'<a class="tile rv" href="{href}">{icon(ic)}<h3>{esc(h)}</h3><p>{esc(p)}</p><span class="go">{go} {icon("arrow")}</span></a>'

def enquiry_form(r, heading="Tell us what you need", sub="Four quick questions, then your details. We reply with a recommendation and a quotation, not a sales script.", interest=None):
    def opts(items, sel=None): return "".join(f'<option value="{esc(o)}"{" selected" if o == sel else ""}>{esc(o)}</option>' for o in items)
    interests = ["Buying radios", "Radio hire", "System design", "Installation", "Coverage testing", "Programming and configuration", "Technical support", "Yacht connectivity", "Not sure yet"]
    inds = [i["name"] for i in C.INDUSTRIES] + ["Domestic or leisure", "Other"]
    return f'''<div class="form-card"><h2 style="font-size:1.6rem">{esc(heading)}</h2><p class="lead" style="font-size:1rem">{esc(sub)}</p>
<form class="wiz" data-enquiry novalidate action="mailto:{CO["email"]}" method="post" enctype="text/plain" style="margin-top:1.4rem">
<div class="wiz-progress" aria-hidden="true"><span></span><span></span><span></span></div>
<fieldset class="step active"><legend>1. What are you looking for?</legend>
<div class="field"><label class="lbl" for="f-interest">I'm interested in</label><select id="f-interest" name="interest" required><option value="">Choose one</option>{opts(interests, interest)}</select></div>
<div class="field"><label class="lbl" for="f-industry">Industry or sector</label><select id="f-industry" name="industry" required><option value="">Choose one</option>{opts(inds)}</select></div>
</fieldset>
<fieldset class="step"><legend>2. About your team and site</legend>
<div class="row2"><div class="field"><label class="lbl" for="f-users">How many people need radios?</label><select id="f-users" name="users" required><option value="">Choose one</option>{opts(["1 to 5", "6 to 15", "16 to 50", "51 to 150", "More than 150", "Not sure"])}</select></div>
<div class="field"><label class="lbl" for="f-env">Where will they be used?</label><select id="f-env" name="environment" required><option value="">Choose one</option>{opts(["Indoors", "Outdoors", "Indoors and outdoors", "On the water", "Hazardous area (ATEX)", "Not sure"])}</select></div></div>
<div class="field"><label class="lbl" for="f-loc">Location (town or postcode)</label><input id="f-loc" name="location" type="text" autocomplete="postal-code" required></div>
<div class="field"><label class="lbl" for="f-use">What will they be used for? <span style="font-weight:400;color:var(--dim)">(optional)</span></label><textarea id="f-use" name="use" rows="3"></textarea><p class="hint">For example: site security patrols, coordinating deliveries, a one-day event.</p></div>
</fieldset>
<fieldset class="step"><legend>3. Your details</legend>
<div class="row2"><div class="field"><label class="lbl" for="f-name">Name</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label class="lbl" for="f-company">Company <span style="font-weight:400;color:var(--dim)">(optional)</span></label><input id="f-company" name="company" type="text" autocomplete="organization"></div></div>
<div class="row2"><div class="field"><label class="lbl" for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label class="lbl" for="f-phone">Phone <span style="font-weight:400;color:var(--dim)">(optional)</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div></div>
<input type="hidden" id="f-items" name="quote_items" value="">
<div class="field hp" aria-hidden="true"><label>Leave blank <input name="website" tabindex="-1" autocomplete="off"></label></div>
<p class="hint">We use these details only to reply to your enquiry. See our <a href="{r}privacy/">privacy notice</a>.</p>
</fieldset>
<div class="wiz-nav"><button class="btn btn-ghost back" type="button" data-back hidden>Back</button>
<button class="btn btn-primary" type="button" data-next>Continue {icon("arrow")}</button>
<button class="btn btn-primary" type="submit" data-send hidden>Send enquiry</button></div>
<noscript><p class="hint">JavaScript is off, so all steps are shown. The Send button opens your email app.</p><button class="btn btn-primary" type="submit">Send enquiry</button></noscript>
<div class="form-status" role="status" aria-live="polite" tabindex="-1"></div>
</form></div>'''

def final_cta(r, interest=None, heading="Find the right radio for the job", lead=None):
    lead = lead or "Tell us how you work. We will recommend the right equipment, whether you buy, hire or need a full system designed and installed."
    return f'''<section class="cta-final" id="enquire"><div class="wrap"><div class="inner">
<div><span class="eyebrow">Speak to an expert</span><h2>{esc(heading)}</h2><p class="lead">{esc(lead)}</p>
<ul class="checklist"><li>{icon("check")}Independent advice across all major brands</li><li>{icon("check")}Clear quotation with VAT shown</li><li>{icon("check")}Prefer to talk? Call <a href="tel:{CO["phone_tel"]}"><strong>{CO["phone"]}</strong></a></li></ul></div>
{enquiry_form(r, interest=interest)}</div></div></section>'''

# ----------------------------------------------------------------------------------- pages
def home():
    r = ""
    feat = ["motorola-dp4401e", "motorola-dp3441e", "motorola-sl1600", "motorola-r5-non-keypad-nkp", "kenwood-tk3701d", "kenwood-tk3501t", "g-shape-earpiece", "motorola-slr5500"]
    svc_tiles = "".join(tile(f'services/{s["slug"]}/', s["icon"], s["name"], s["short"]) for s in C.SERVICES)
    ind_tiles = "".join(tile(f'industries/{i["slug"]}/', i["icon"], i["name"], i["tile"], "Explore") for i in C.INDUSTRIES)
    cards = "".join(pcard(BY_SLUG[s], r) for s in feat)
    chips = "".join(f'<a href="shop/{c[0]}/">{esc(c[1])}</a>' for c in C.CATEGORIES)
    brands = "".join(f"<li>{b}</li>" for b in C.BRANDS)
    faqs = C.FAQS_GENERAL[:6]
    if REVIEWS:
        rc = "".join(f'<figure class="tile rv" style="margin:0"><blockquote style="margin:0"><p>&ldquo;{esc(x["text"])}&rdquo;</p></blockquote><figcaption style="color:var(--dim);font-size:.85rem">{esc(x.get("name",""))}{" &middot; " + esc(x["date"]) if x.get("date") else ""}{" &middot; " + "&#9733;" * int(x["rating"]) if x.get("rating") else ""}</figcaption></figure>' for x in REVIEWS[:6])
        feedback = f'<section><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Customer feedback</span><h2>What customers say</h2><p class="lead">Reviews from our Yell listing.</p></div><div class="grid g3">{rc}</div><p style="margin-top:1.5rem"><a class="link-arrow" href="{CO["yell_reviews"]}" target="_blank" rel="noopener">Read all reviews on Yell {icon("arrow")}</a></p></div></section>'
    else:
        feedback = f'<section><div class="wrap"><div class="note rv"><strong>Customer feedback.</strong> Read what customers say about PTT Solutions on our <a href="{CO["yell_reviews"]}" target="_blank" rel="noopener">Yell listing</a>.</div></div></section>'
    tk = BY_SLUG.get("kenwood-tk3501t")
    tk_img = esc(pimg_src(tk, r)) if tk else ""
    tk_price = money(tk["price"]) if tk else ""
    svc_links = "".join(f'<a class="x-svc" href="services/{s["slug"]}/">{icon(s["icon"])}<span><strong>{esc(s["name"])}</strong><small>{esc(s["short"])}</small></span>{icon("arrow")}</a>' for s in C.SERVICES)
    shots = [("industries/security/","security-guard","Security guard using a radio","Security","Discreet, dependable communication for patrols and events."),
             ("industries/warehousing-logistics/","warehouse-radio","Warehouse worker using a radio","Warehousing","Hands-free radios across large, metal buildings."),
             ("industries/retail/","retail-worker","Retail worker on a call","Retail and hospitality","Shop floor, tills and stockroom in step."),
             ("industries/yachts-marine/","vessel-helm","Helm of a vessel","Marine","Crew, deck and interior communication afloat."),
             ("services/yacht-connectivity/","yacht-aerial","Aerial view of a yacht at sea","Yacht connectivity","Managed Starlink and VPN at sea."),
             ("industries/security/","security-earpiece","Security professional with an earpiece","Earpieces","Covert kits and headsets matched to your radios."),
             ("industries/events-entertainment/","audio-equipment","Audio equipment","Events","Temporary systems for live events and productions."),
             ("industries/yachts-marine/","boat-cockpit","Boat cockpit","On the water","Marine radios for leisure craft and crews.")]
    slides = "".join(f'<a class="x-slide" href="{h}"><img src="assets/img/{img}.jpg" alt="{alt}" width="349" height="232" loading="lazy"><span class="x-slide-t">{cap}</span><span class="x-slide-s">{sub}</span></a>' for h,img,alt,cap,sub in shots)
    feat_home = ["kenwood-tk3501t", "kenwood-tk3701d", "motorola-dp4401e", "motorola-r5-non-keypad-nkp"]
    pcards = "".join(f'<a class="x-prod" href="shop/{p["slug"]}/"><span class="x-prod-img"><img src="{esc(pimg_src(p, r))}" alt="{esc(p["name"])}" width="500" height="500" loading="lazy" referrerpolicy="no-referrer"><span class="x-fallback">{icon("radio")}</span></span><span class="x-prod-b">{esc(p["brand"])}</span><span class="x-prod-n">{esc(p["name"])}</span><span class="x-prod-p">{"From " if p["from_price"] else ""}{money(p["price"])} <small>ex VAT</small></span></a>' for p in (BY_SLUG[s] for s in feat_home if s in BY_SLUG))
    body = f'''
<section class="x-hero"><div class="wrap">
<p class="x-kicker rv">Digital communication equipment in the UK</p>
<h1 class="rv">Clear on every channel.<br>Connected on every ocean.</h1>
<p class="x-sub rv d1">Two-way radios for security and business from every major brand. And now, managed Starlink for private yachts.</p>
<div class="x-ctas rv d2"><a class="btn btn-primary" href="shop/">Shop radios</a><a class="x-link" href="services/yacht-connectivity/">Yacht connectivity &rsaquo;</a></div>
</div>
<figure class="x-hero-img rv d2"><img src="assets/img/hero-man-radio.jpg" alt="Professional using a two-way radio" width="1528" height="550" fetchpriority="high"></figure>
<ul class="x-meta rv d3"><li>Multi-brand and independent</li><li>System design to installation</li><li>Based in {CO["town"]}, Essex</li></ul>
</section>

<section class="x-statement"><div class="wrap"><p class="rv">Over 10 years supplying every major brand. <span>Recommended by what you need, never by the label on the box.</span></p>
<ul class="x-brands rv d1">{brands}</ul></div></section>

<section class="x-duo"><div class="x-duo-grid">
<a class="x-panel x-panel-light rv" href="shop/kenwood-tk3501t/">
<p class="x-eyebrow">Our specialist radio</p>
<h2>Kenwood TK-3501T</h2>
<p class="x-panel-s">Licence-free. Built to be heard.</p>
<span class="x-panel-links"><span class="btn btn-primary btn-sm">Buy from {tk_price}</span><span class="x-link">Hire &rsaquo;</span></span>
<span class="x-panel-prod"><img src="{tk_img}" alt="Kenwood TK-3501T" width="500" height="500" loading="lazy" referrerpolicy="no-referrer"><span class="x-fallback">{icon("radio")}</span></span>
</a>
<a class="x-panel x-panel-dark rv d1" href="services/yacht-connectivity/">
<p class="x-eyebrow">New &middot; Yacht connectivity</p>
<h2>Starlink at sea.</h2>
<p class="x-panel-s">Bonded, secured and managed for you.</p>
<span class="x-panel-links"><span class="btn btn-primary btn-sm">Learn more</span><span class="x-link">Book an audit &rsaquo;</span></span>
<svg class="x-sea" viewBox="0 0 480 300" aria-hidden="true"><defs><linearGradient id="xg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9b489" stop-opacity=".55"/><stop offset="1" stop-color="#c9b489" stop-opacity="0"/></linearGradient></defs>
<g fill="none" stroke="#c9b489" stroke-linecap="round"><path d="M240 120a40 40 0 0 1 0 0" /><path d="M200 112a56 56 0 0 1 80 0" stroke-width="2.2" opacity=".9"/><path d="M178 92a88 88 0 0 1 124 0" stroke-width="2" opacity=".6"/><path d="M156 72a120 120 0 0 1 168 0" stroke-width="1.8" opacity=".35"/></g>
<circle cx="240" cy="132" r="5" fill="#c9b489"/><path d="M240 137v34" stroke="#c9b489" stroke-width="2"/>
<path d="M150 196h196l-22 26H178z" fill="#f2ede3"/><path d="M190 196v-16h88l14 16z" fill="#d9d3c7"/><path d="M214 180v-9h44l8 9z" fill="#b9b2a5"/>
<path d="M0 232c40 0 60-8 100-8s60 8 100 8 60-8 100-8 60 8 100 8 60-8 80-8" fill="none" stroke="#c9b489" stroke-opacity=".5" stroke-width="1.5"/>
<path d="M0 252c40 0 60-8 100-8s60 8 100 8 60-8 100-8 60 8 100 8 60-8 80-8" fill="none" stroke="#c9b489" stroke-opacity=".28" stroke-width="1.5"/>
<rect x="0" y="222" width="480" height="78" fill="url(#xg)" opacity=".25"/></svg>
</a>
</div></section>

<section class="x-why" id="why"><div class="wrap">
<h2 class="x-h rv">Why PTT.</h2>
<div class="x-why-grid">
<div class="x-why-c rv">{icon("advice")}<h3>Impartial advice</h3><p>We recommend by requirement, not brand, across every major manufacturer.</p></div>
<div class="x-why-c rv d1">{icon("install")}<h3>Installation</h3><p>On-site setup, feature operation and coverage testing before we hand over.</p></div>
<div class="x-why-c rv d2">{icon("support")}<h3>Product support</h3><p>Programming, repairs, batteries and upgrades for as long as you need.</p></div>
<div class="x-why-c rv d3">{icon("design")}<h3>Solution design</h3><p>A system planned around your site, your team and how you really work.</p></div>
</div>
<div class="x-trust rv"><h3>Advice you can trust, because we are not tied to one brand.</h3>
<ul><li>Independent, multi-brand advice</li><li>One team from design to installation and support</li><li>Coverage tested on your site, not quoted from a data sheet</li><li>Licence-free and licensed options explained plainly</li><li>Clear pricing with VAT shown</li></ul></div>
</div></section>

<section class="x-light"><div class="wrap">
<h2 class="x-h rv">The future of digital communication.</h2>
<p class="x-lead rv">Digital and analogue radios for retail, industry, hospitality and the home. Choose the licence that fits.</p>
<div class="x-pair">
<a class="x-card rv" href="shop/licensed-radios/"><p class="x-eyebrow">For business</p><h3>Licensed radios</h3><p>Greater range, dedicated channels and the reliability that security, industry and large sites depend on.</p><span class="x-link">Shop licensed &rsaquo;</span></a>
<a class="x-card rv d1" href="shop/licence-free-radios/"><p class="x-eyebrow">For leisure and smaller teams</p><h3>Licence-free radios</h3><p>Ready out of the box, with no paperwork to sort first.</p><span class="x-link">Shop licence-free &rsaquo;</span></a>
</div></div></section>

<section class="x-shop"><div class="wrap">
<div class="x-row-head rv"><h2 class="x-h">Popular radios.</h2><a class="x-link" href="shop/">View the full range &rsaquo;</a></div>
<div class="x-prods rv">{pcards}</div>
<div class="x-chips rv">{chips}</div>
</div></section>

<section class="x-sectors"><div class="wrap">
<div class="x-row-head rv"><h2 class="x-h">Wherever people need to talk.</h2>
<div class="x-nav"><button type="button" class="x-arrow" data-scroll="-1" aria-label="Previous">{icon("arrow","flip")}</button><button type="button" class="x-arrow" data-scroll="1" aria-label="Next">{icon("arrow")}</button></div></div>
</div>
<div class="x-track rv" data-track tabindex="0" aria-label="Sectors we serve">{slides}<a class="x-slide x-slide-more" href="industries/"><span class="x-slide-t">All industries</span><span class="x-slide-s">Construction, education, facilities and more &rsaquo;</span></a></div>
</section>

<section class="x-yacht" id="yacht-connectivity"><div class="wrap">
<p class="x-kicker rv">Yacht connectivity</p>
<h2 class="x-h x-h-xl rv">Home-grade internet.<br>Anywhere at sea.</h2>
<p class="x-lead rv">A registered Starlink reseller. We design, install and monitor the whole link, so owners, guests and crew simply stay connected.</p>
<div class="x-tiers">
<div class="x-tier rv"><h3>Connectivity</h3><p class="x-tier-s">Airtime, simply managed.</p><ul><li>Starlink maritime airtime</li><li>One monthly invoice</li><li>Plan and account management</li></ul></div>
<div class="x-tier x-tier-feat rv d1"><p class="x-eyebrow">Most chosen</p><h3>Managed</h3><p class="x-tier-s">Never drops. Always secure.</p><ul><li>Everything in Connectivity</li><li>Multi-Starlink bonding with cellular and VSAT failover</li><li>Managed VPN for home-region streaming</li><li>Owner, guest and crew networks kept apart</li><li>Remote monitoring and alerts</li></ul></div>
<div class="x-tier rv d2"><h3>Fully managed IT</h3><p class="x-tier-s">Your onboard IT team.</p><ul><li>Everything in Managed</li><li>Round-the-clock support</li><li>Firewall and cyber compliance</li><li>Crew Wi-Fi onboarding</li><li>AV and streaming support</li></ul></div>
</div>
<p class="x-proof rv">Our managed VPN is trusted by Castor Marine.</p>
<div class="x-ctas rv"><a class="btn btn-primary" href="contact/?interest=Yacht+connectivity">Book a free connectivity audit</a><a class="x-link" href="services/yacht-connectivity/">How it works &rsaquo;</a></div>
</div></section>

<section class="x-services" id="solutions"><div class="wrap">
<div class="x-row-head rv"><h2 class="x-h">Everything, from one team.</h2><a class="x-link" href="services/">All services &rsaquo;</a></div>
<div class="x-svc-grid rv">{svc_links}</div>
<ol class="x-steps rv"><li><span>01</span><strong>Discuss</strong>How your teams work, and what goes wrong today.</li><li><span>02</span><strong>Design</strong>Equipment and, for larger sites, a channel plan.</li><li><span>03</span><strong>Configure</strong>Radios arrive programmed and ready to use.</li><li><span>04</span><strong>Install and test</strong>On-site set-up, training and coverage testing.</li></ol>
</div></section>

<section class="x-light x-hire"><div class="wrap">
<h2 class="x-h rv">Hire or buy.</h2>
<p class="x-lead rv">Short-term hire for events, projects and trials, or buy outright for a permanent fleet.</p>
<div class="x-ctas rv"><a class="btn btn-dark" href="services/radio-hire/">Ask about hire</a><a class="x-link x-link-dark" href="shop/">Browse the shop &rsaquo;</a></div>
</div></section>

<section class="x-faq"><div class="wrap narrow"><h2 class="x-h rv">Questions.</h2>{faq_block(faqs)}<p><a class="x-link" href="faq/">More questions answered &rsaquo;</a></p></div></section>

<section class="x-connect"><div class="wrap">
<h2 class="x-h x-h-xl rv">Get connected.</h2>
<p class="x-lead rv">Talk to a specialist about radios, hire or connectivity at sea.</p>
<a class="x-phone rv" href="tel:{CO["phone_tel"]}">{CO["phone"]}</a>
<p class="x-contact rv"><a href="mailto:{CO["email"]}">{CO["email"]}</a> <span>&middot;</span> {CO["street"]}, {CO["town"]} {CO["postcode"]} <span>&middot;</span> <a href="{CO["yell_reviews"]}" target="_blank" rel="noopener">Reviews on Yell</a></p>
<form class="a-signup rv" data-signup data-endpoint="{esc(FORM_ENDPOINT)}" data-email="{CO["email"]}" novalidate>
<label for="su-email">Join our mailing list</label>
<div class="a-signup-row"><input id="su-email" name="email" type="email" autocomplete="email" placeholder="Email address" required><button class="btn btn-primary" type="submit">Subscribe</button></div>
<p class="a-signup-msg" role="status" aria-live="polite"></p>
</form>
</div></section>
{final_cta(r)}'''
    org = {"@context": "https://schema.org", "@type": ["Organization", "LocalBusiness"], "name": CO["name"], "alternateName": "PTT Solutions",
           "url": SITE_URL + "/", "logo": SITE_URL + "/assets/img/logo.png", "image": SITE_URL + "/assets/img/hero-man-radio.jpg",
           "telephone": CO["phone_tel"], "email": CO["email"],
           "address": {"@type": "PostalAddress", "streetAddress": CO["street"], "addressLocality": CO["town"], "addressRegion": CO["county"], "postalCode": CO["postcode"], "addressCountry": "GB"},
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "08:00", "closes": "17:00"}],
           "areaServed": "GB", "description": "Independent UK supplier of two-way radios, radio systems, programming, installation, coverage testing and hire.",
           "brand": [{"@type": "Brand", "name": b} for b in C.BRANDS]}
    web = {"@context": "https://schema.org", "@type": "WebSite", "name": "PTT Solutions", "url": SITE_URL + "/"}
    return layout("", "Two-Way Radios UK: Supply, Systems, Hire and Installation | PTT Solutions",
                  "Independent UK supplier of two-way radios from Motorola, Kenwood, Hytera, Icom, RugGear and Telo. Radio systems, programming, installation, coverage testing and hire.",
                  body, depth=0, schema=[org, web, faq_schema(faqs)], hero_preload="assets/img/hero-man-radio.jpg", priority=1.0)

def shop_toolbar():
    return f'''<div class="toolbar"><div class="searchbox">{icon("search")}<label class="sr" for="q">Search products</label><input id="q" type="search" placeholder="Search by name or model, e.g. DP4401e" autocomplete="off"></div>
<label class="sr" for="sort">Sort</label><select id="sort"><option value="featured">Sort: Featured</option><option value="price-asc">Price: low to high</option><option value="price-desc">Price: high to low</option><option value="name">Name: A to Z</option></select></div>
<p class="result-count" aria-live="polite"><span id="count"></span> shown</p>'''

def compare_ui():
    return f'''<div class="comparebar" id="comparebar" role="region" aria-label="Compare products"><span><strong id="cmp-n">0</strong> selected (choose 2 or 3)</span>
<button class="btn btn-primary btn-sm" id="cmp-go" type="button" disabled>Compare</button><button class="btn btn-ghost btn-sm" id="cmp-clear" type="button">Clear</button></div>
<dialog id="cmpdlg" aria-labelledby="cmp-title"><div class="dlg-head"><h2 id="cmp-title">Compare products</h2><button class="btn btn-ghost btn-sm" type="button" data-close>Close</button></div><div class="dlg-body" id="cmp-table"></div></dialog>'''

def shop_index():
    r = "../"
    counts = {c[0]: sum(1 for p in PRODUCTS if c[0] in p["categories"]) for c in C.CATEGORIES}
    brands = sorted({p["brand"] for p in PRODUCTS})
    catbox = "".join(f'<label><input type="checkbox" name="cat" value="{c[0]}"> {esc(c[1])} <span style="color:var(--dim)">({counts[c[0]]})</span></label>' for c in C.CATEGORIES if counts[c[0]])
    brandbox = "".join(f'<label><input type="checkbox" name="brand" value="{esc(b)}"> {esc(b)}</label>' for b in brands)
    cards = "".join(pcard(p, r, compare=True) for p in PRODUCTS)
    chips = "".join(f'<a href="{c[0]}/">{esc(c[1])}</a>' for c in C.CATEGORIES)
    body = page_hero(r, [("Shop", None)], "Two-way radios and accessories", "Search by model or name, filter by category and brand, and compare up to three products. Prices exclude VAT.") + f'''
<section style="padding-top:2.5rem"><div class="wrap">
<div class="chips" aria-label="Categories">{chips}</div>
<div class="shop">
<form id="filters" class="filters" aria-label="Filter products"><h2>Filter</h2>
<fieldset><legend>Category</legend>{catbox}</fieldset>
<fieldset><legend>Brand</legend>{brandbox}</fieldset>
<fieldset><legend>Availability</legend><label><input type="checkbox" id="f-stock"> In stock only</label></fieldset>
<button class="btn btn-ghost btn-sm" type="button" id="reset">Reset filters</button></form>
<div>{shop_toolbar()}
<div class="pgrid" id="plist">{cards}</div>
<div class="empty" id="none"><p><strong>No products match.</strong></p><p>We supply far more than is listed online. <a href="{r}contact/?interest=Buying+radios">Tell us what you need</a> and we will quote.</p></div>
<div class="note" style="margin-top:2rem"><strong>Prices and stock</strong> are shown as listed on our online shop and exclude VAT at 20%. Some products show a starting price because it depends on the variant you choose. Orders are completed securely on our shop; you can also request a quotation for any product. Items marked Sample listing are examples used while the new shop is being set up and are quote-only.</div>
</div></div></div></section>
{compare_ui()}{final_cta(r, interest="Buying radios", heading="Can't find what you need?", lead="We supply all major brands and not everything is listed online. Tell us what you are looking for.")}'''
    sch = [crumb_schema("shop/", [("Shop", None)]), {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Two-way radios and accessories", "url": SITE_URL + "/shop/"}]
    return layout("shop/", "Buy Two-Way Radios UK: Motorola and Kenwood Radios | PTT Solutions Shop",
                  "Shop digital and analogue two-way radios, ATEX radios, repeaters, earpieces and accessories from Motorola and Kenwood. Prices shown ex VAT, UK delivery.", body, schema=sch, priority=0.9)

def category_page(c):
    slug, label, ic, intro, who = c
    r = "../../"
    prods = [p for p in PRODUCTS if slug in p["categories"]]
    chips = "".join(f'<a href="{r}shop/{k[0]}/"{" aria-current=page" if k[0]==slug else ""}>{esc(k[1])}</a>' for k in C.CATEGORIES)
    if prods:
        listing = f'{shop_toolbar()}<div class="pgrid" id="plist">' + "".join(pcard(p, r, compare=True) for p in prods) + f'</div><div class="empty" id="none"><p>No products match your search.</p></div>'
        extra = compare_ui()
    else:
        listing = f'<div class="note warn"><strong>Not yet listed online.</strong> We supply {esc(label.lower())}, but they are not on our online shop yet. Tell us what you need and we will recommend and quote.<div class="cta-row"><a class="btn btn-primary" href="{r}contact/?interest=Buying+radios">Request a quote {icon("arrow")}</a><a class="btn btn-ghost" href="{r}shop/">Browse all products</a></div></div>'
        extra = ""
    related = [i for i in C.INDUSTRIES if slug in i["cats"]]
    rel_html = ""
    if related:
        rel_html = f'<section class="band"><div class="wrap"><div class="sec-head"><span class="eyebrow">Where they are used</span><h2>Industries that use {esc(label.lower())}</h2></div><div class="grid g3">' + "".join(tile(f'{r}industries/{i["slug"]}/', i["icon"], i["name"], i["tile"], "Explore") for i in related[:6]) + '</div></div></section>'
    body = page_hero(r, [("Shop", r+"shop/"), (label, None)], label, intro) + f'''
<section style="padding-top:2.5rem"><div class="wrap"><div class="chips">{chips}</div>
<p style="color:var(--muted)"><strong style="color:#fff">Best for:</strong> {esc(who)}</p>{listing}</div></section>
{rel_html}{extra}{final_cta(r, interest="Buying radios", heading=f"Need help choosing {label.lower()}?")}'''
    sch = [crumb_schema(f"shop/{slug}/", [("Shop", None), (label, None)])]
    return layout(f"shop/{slug}/", f"{label} UK: Buy or Get a Quote | PTT Solutions", f"{intro[:150].rstrip('. ')}. Independent advice and UK supply from PTT Solutions.", body, schema=sch, priority=0.8)

def product_page(p):
    r = "../../"
    primary = next((c for c in p["categories"] if c in CAT and c not in ("handheld-radios",)), p["categories"][0])
    primary_label = CAT[primary][1]
    relp = [x for x in PRODUCTS if x["slug"] != p["slug"] and primary in x["categories"]][:4]
    acc = [] if "accessories" in p["categories"] or "earpieces-headsets" in p["categories"] else [x for x in PRODUCTS if "earpieces-headsets" in x["categories"] or "accessories" in x["categories"]][:4]
    feats = "".join(f'<li>{icon("check")}{esc(f)}</li>' for f in p["features"])
    specs = "".join(f"<tr><th scope=row>{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in p["specs"])
    stock = f'<span class="stock{"" if p["in_stock"] else " out"}">{"In stock" if p["in_stock"] else "Currently out of stock. Ask us for the lead time."}</span>'
    var_note = "<br>Prices start from the figure shown and vary with the variant you choose on the shop." if p["from_price"] else ""
    badge = f'<span class="badge {p["tag"].lower()}">{esc(p["tag"])}</span>' if p.get("tag") else ""
    if p.get("demo"): badge = '<span class="badge sample">Sample listing</span>'
    buy = (f'<a class="btn btn-primary" href="{r}contact/?interest=Buying+radios">Request a quote {icon("arrow")}</a>' if p.get("demo")
           else f'<a class="btn btn-primary" href="{esc(p["url"])}" target="_blank" rel="noopener">Buy on our secure shop {icon("arrow")}</a>')
    ship = (f'Quoted items: delivery is confirmed on your quotation. <a href="{r}delivery/">Delivery, VAT and returns</a>.' if p.get("demo")
            else f'Orders are completed on our online shop, where shipping is {CO["shipping"]} pounds per order. <a href="{r}delivery/">Delivery, VAT and returns</a>.')
    body = page_hero(r, [("Shop", r+"shop/"), (primary_label, r+f"shop/{primary}/"), (p["model"], None)], p["name"], p["blurb"]) .replace('<div class="page-hero">', '<div class="page-hero" style="padding-bottom:2rem">') + f'''
<section style="padding-top:2.5rem"><div class="wrap"><div class="pdp">
<div class="pimg" style="padding:0">{badge}{img_tag(p, r)}</div>
<div><span class="pbrand">{esc(p["brand"])} &middot; {esc(p["model"])}</span>
<div class="pricebox">{price_html(p)}<div class="vat">{inc(p["price"])} including VAT at 20%{var_note}</div><div style="margin-top:.6rem">{stock}</div></div>
<div class="cta-row" style="margin-top:0">{buy}
<button class="btn btn-ghost" type="button" data-quote-add data-slug="{p["slug"]}" data-name="{esc(p["name"])}">Add to quote</button></div>
<p class="hint" style="margin-top:1rem">{ship}</p>
<h2 style="font-size:1.3rem;margin-top:2rem">Key features</h2><ul class="checklist">{feats}</ul>
<h2 style="font-size:1.3rem;margin-top:2rem">Specification</h2><table class="spec"><tbody>{specs}</tbody></table>
<div class="note"><strong>Before you order.</strong> Frequency band, licensing and accessory compatibility depend on your use. Tell us how you will use it and we will confirm it is the right fit. <a href="{r}contact/?interest=Buying+radios">Ask about this product</a>.</div>
</div></div></div></section>
''' + (f'<section class="band"><div class="wrap"><div class="sec-head"><h2>Related accessories</h2><p class="lead">Accessories are radio-specific. Ask us to confirm the right fit for your model before you order.</p></div><div class="pgrid">' + "".join(pcard(x, r) for x in acc) + '</div></div></section>' if acc else "") + \
    (f'<section><div class="wrap"><div class="sec-head"><h2>More in {esc(primary_label.lower())}</h2></div><div class="pgrid">' + "".join(pcard(x, r) for x in relp) + '</div></div></section>' if relp else "") + final_cta(r, interest="Buying radios", heading=f"Questions about the {p['model']}?")
    offer = {"@type": "Offer", "priceCurrency": "GBP", "price": f'{p["price"]:.2f}', "priceValidUntil": f"{date.today().year+1}-12-31",
             "availability": "https://schema.org/InStock" if p["in_stock"] else "https://schema.org/OutOfStock", "url": SITE_URL + f"/shop/{p['slug']}/",
             "seller": {"@type": "Organization", "name": CO["name"]},
             "priceSpecification": {"@type": "PriceSpecification", "price": f'{p["price"]:.2f}', "priceCurrency": "GBP", "valueAddedTaxIncluded": False}}
    if p["from_price"]: offer = {"@type": "AggregateOffer", "priceCurrency": "GBP", "lowPrice": f'{p["price"]:.2f}', "offerCount": 1, "availability": offer["availability"], "url": offer["url"]}
    prod = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "sku": p["model"], "mpn": p["model"], "description": p["blurb"], "image": [pimg_abs(p)] if pimg_abs(p) else [],
            "brand": {"@type": "Brand", "name": p["brand"]}, "offers": offer}
    schema = [crumb_schema(f'shop/{p["slug"]}/', [("Shop", None), (primary_label, None), (p["model"], None)])]
    if not p.get("demo"): schema.insert(0, prod)
    return layout(f'shop/{p["slug"]}/', f'{p["name"]} | Buy UK | PTT Solutions', f'{p["blurb"]} Price from {money(p["price"])} ex VAT. Independent UK supplier.'[:300], body,
                  schema=schema, priority=0.7)

def shop_missing_note(): return ""

def industries_index():
    r = "../"
    tiles = "".join(tile(f'{i["slug"]}/', i["icon"], i["name"], i["tile"], "Explore") for i in C.INDUSTRIES)
    body = page_hero(r, [("Industries", None)], "Radio solutions for every sector", "Different sectors have different challenges. Choose yours to see what to consider, what we recommend and how we help.") + f'<section><div class="wrap"><div class="grid g3">{tiles}</div></div></section>' + final_cta(r)
    return layout("industries/", "Two-Way Radios by Industry | PTT Solutions", "Two-way radio solutions for marine, security, construction, retail, hospitality, warehousing, events, education, industrial and facilities management.", body,
                  schema=[crumb_schema("industries/", [("Industries", None)])], priority=0.8)

def industry_page(i):
    r = "../../"
    ch = "".join(f'<div class="tile rv"><h3>{esc(h)}</h3><p>{esc(t)}</p></div>' for h, t in i["challenges"])
    why = "".join(f'<li>{icon("check")}{esc(w)}</li>' for w in i["why"])
    media = (f'<div class="media rv d1" style="background-image:url({r}assets/img/{i["image2"] if i.get("image2") else i["image"]})" role="img" aria-label="{esc(i["alt2"] if i.get("image2") else i["alt"])}"></div>' if i.get("image") else f'<div class="media panel rv d1">{icon(i["icon"])}</div>')
    prods = "".join(pcard(BY_SLUG[s], r) for s in i["products"])
    cats = "".join(f'<a href="{r}shop/{c}/">{esc(CAT[c][1])}</a>' for c in i["cats"])
    acc = "".join(f"<li>{icon('check')}{esc(a)}</li>" for a in i["accessories"])
    svc = "".join(tile(f'{r}services/{s}/', SVC[s]["icon"], SVC[s]["name"], SVC[s]["short"]) for s in i["services"])
    consider = "".join(f"<li>{esc(c)}</li>" for c in i["consider"])
    body = page_hero(r, [("Industries", r+"industries/"), (i["name"], None)], i["h1"], i["lead"], img=i.get("image"), eyebrow=i["name"],
                     extra=f'<div class="cta-row"><a class="btn btn-primary" href="#enquire">Request a quote</a><a class="btn btn-ghost" href="{r}shop/">Browse the shop</a></div>') + f'''
<section><div class="wrap"><div class="sec-head rv"><span class="eyebrow">The challenge</span><h2>What makes {esc(i["name"].lower())} different</h2></div>
<div class="grid g2">{ch}</div></div></section>
<section class="band"><div class="wrap split"><div class="rv"><span class="eyebrow">Why radios</span><h2>What good communication gives you</h2><ul class="checklist">{why}</ul>
<div class="note" style="margin-top:1.6rem"><strong>An example.</strong> {esc(i["scenario"])}</div></div>{media}</div></section>
<section><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Recommended equipment</span><h2>Where we would start</h2><p class="lead">{esc(i["equipment_intro"])}</p></div>
<div class="chips rv">{cats}</div><div class="pgrid rv">{prods}</div>
<div class="split" style="margin-top:3rem;align-items:start"><div><h3>Useful accessories</h3><ul class="checklist">{acc}</ul></div><div class="note"><strong>Worth considering</strong><ul style="margin:.6rem 0 0">{consider}</ul></div></div></div></section>
<section class="band"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">How we help</span><h2>Services for {esc(i["name"].lower())}</h2></div><div class="grid g4">{svc}</div></div></section>
<section><div class="wrap narrow"><div class="sec-head"><span class="eyebrow">Questions</span><h2>{esc(i["name"])}: common questions</h2></div>{faq_block(i["faqs"])}</div></section>
{final_cta(r, heading=f"Radios for {i['name'].lower()}: let's talk")}'''
    return layout(f'industries/{i["slug"]}/', i["title"], i["desc"], body, og_image=("assets/img/" + i["image"]) if i.get("image") else "assets/img/hero-man-radio.jpg",
                  schema=[crumb_schema(f'industries/{i["slug"]}/', [("Industries", None), (i["name"], None)]), faq_schema(i["faqs"])], priority=0.8)

def services_index():
    r = "../"
    tiles = "".join(tile(f'{s["slug"]}/', s["icon"], s["name"], s["short"]) for s in C.SERVICES)
    body = page_hero(r, [("Services", None)], "Radio services, from advice to aftercare", "One team to advise, design, configure, install, test, hire out and support your radio communications.") + f'<section><div class="wrap"><div class="grid g4">{tiles}</div></div></section>' + final_cta(r)
    return layout("services/", "Two-Way Radio Services: Design, Installation and Hire | PTT Solutions", "Consultancy, system design, programming, installation, coverage testing, hire and technical support for two-way radio users across the UK.", body,
                  schema=[crumb_schema("services/", [("Services", None)])], priority=0.8)

def service_page(s):
    r = "../../"
    body_p = "".join(f"<p>{esc(t)}</p>" for t in s["body"])
    pts = "".join(f'<li>{icon("check")}{esc(t)}</li>' for t in s["points"])
    others = "".join(tile(f'{r}services/{o["slug"]}/', o["icon"], o["name"], o["short"]) for o in C.SERVICES if o["slug"] != s["slug"])[:0]
    other_tiles = "".join(tile(f'{r}services/{o["slug"]}/', o["icon"], o["name"], o["short"]) for o in C.SERVICES if o["slug"] != s["slug"])[:]
    interest = {"radio-hire": "Radio hire", "system-design": "System design", "installation": "Installation", "coverage-testing": "Coverage testing", "radio-programming": "Programming and configuration", "technical-support": "Technical support", "yacht-connectivity": "Yacht connectivity"}.get(s["slug"])
    body = page_hero(r, [("Services", r+"services/"), (s["name"], None)], s["h1"], s["lead"], eyebrow="Service") + f'''
<section><div class="wrap split"><div class="rv">{body_p}<ul class="checklist">{pts}</ul>
<div class="note" style="margin-top:1.6rem"><strong>The outcome.</strong> {esc(s["outcome"])}</div></div>
<div class="media panel rv d1">{icon(s["icon"])}</div></div></section>
<section class="band"><div class="wrap"><div class="sec-head"><h2>Other services</h2></div><div class="grid g3">{''.join(tile(f'{r}services/{o["slug"]}/', o["icon"], o["name"], o["short"]) for o in C.SERVICES if o["slug"] != s["slug"] )[:]}</div></div></section>
{final_cta(r, interest=interest, heading=f"Talk to us about {s['name'].lower()}")}'''
    return layout(f'services/{s["slug"]}/', s["title"], s["desc"], body,
                  schema=[crumb_schema(f'services/{s["slug"]}/', [("Services", None), (s["name"], None)]),
                          {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "description": s["desc"], "provider": {"@type": "Organization", "name": CO["name"], "url": SITE_URL + "/"}, "areaServed": "GB"}], priority=0.8)

def about():
    r = "../"
    body = page_hero(r, [("About", None)], "An independent radio specialist", "PTT Solutions supplies and supports professional two-way radio communications from Burnham-On-Crouch, Essex, to customers across the UK.") + f'''
<section><div class="wrap split"><div class="rv"><h2>Independent, so the advice is yours</h2>
<p>We are not tied to one manufacturer. We supply Motorola, Kenwood, Hytera, Icom, RugGear and Telo, so we can recommend whichever genuinely suits your requirement.</p>
<p>Our work runs from a single pair of radios to complete systems: advising, designing, programming, installing, testing and supporting them. We also hire equipment for events and projects.</p>
<p>We serve many sectors, including marine and yachting, security, construction, retail, hospitality, warehousing, events, education, industrial sites and facilities management.</p>
<div class="cta-row"><a class="btn btn-primary" href="{r}contact/">Speak to an expert</a><a class="btn btn-ghost" href="{r}services/">Our services</a></div></div>
<div class="media rv d1" style="background-image:url({r}assets/img/audio-equipment.jpg)" role="img" aria-label="Two-way radio and audio equipment"></div></div></section>
<section class="band"><div class="wrap"><div class="sec-head"><h2>Company details</h2></div>
<table class="spec" style="max-width:640px"><tbody>
<tr><th scope="row">Company</th><td>{CO["name"]}</td></tr><tr><th scope="row">Company number</th><td>{CO["number"]}</td></tr>
<tr><th scope="row">Address</th><td>{CO["street"]}, {CO["town"]}, {CO["county"]} {CO["postcode"]}</td></tr>
<tr><th scope="row">Telephone</th><td><a href="tel:{CO["phone_tel"]}">{CO["phone"]}</a></td></tr>
<tr><th scope="row">Email</th><td><a href="mailto:{CO["email"]}">{CO["email"]}</a></td></tr></tbody></table></div></section>
{final_cta(r)}'''
    return layout("about/", "About PTT Solutions: Independent Two-Way Radio Specialists", "PTT Solutions is an independent, multi-brand supplier of two-way radios and radio systems, based in Burnham-On-Crouch, Essex.", body,
                  schema=[crumb_schema("about/", [("About", None)])], priority=0.5)

def contact():
    r = "../"
    body = page_hero(r, [("Contact", None)], "Speak to an expert", "Call, email or send us the details of what you need. We will come back with a recommendation and a quotation.") + f'''
<section><div class="wrap contact-cols"><div class="rv"><ul class="contact-list">
<li>{icon("phone")}<div><strong>Telephone</strong><a href="tel:{CO["phone_tel"]}">{CO["phone"]}</a></div></li>
<li>{icon("mail")}<div><strong>Email</strong><a href="mailto:{CO["email"]}">{CO["email"]}</a></div></li>
<li>{icon("pin")}<div><strong>Address</strong>{CO["name"]}<br>{CO["street"]}<br>{CO["town"]}, {CO["county"]} {CO["postcode"]}<br><a href="{CO["maps"]}" target="_blank" rel="noopener">View on Google Maps</a></div></li>
<li>{icon("bell")}<div><strong>Opening hours</strong>{CO["hours_short"].capitalize()}<br><span style="color:var(--muted)">We work around the clock for urgent requirements. Call us.</span></div></li>
<li>{icon("check")}<div><strong>Company number</strong>{CO["number"]}</div></li></ul></div>
<div class="rv d1">{enquiry_form(r, heading="Send an enquiry")}</div></div></section>'''
    return layout("contact/", "Contact PTT Solutions: Two-Way Radio Advice and Quotes", "Call 01621 733123 or send an enquiry for two-way radio advice, quotations, hire and installation. PTT Solutions, Burnham-On-Crouch, Essex.", body,
                  schema=[crumb_schema("contact/", [("Contact", None)]), {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact PTT Solutions", "url": SITE_URL + "/contact/"}], priority=0.7)

def quote_page():
    r = "../"
    body = page_hero(r, [("Quote list", None)], "Your quote list", "Products you add appear here. Send them with your details and we will reply with a quotation.") + f'''
<section><div class="wrap contact-cols"><div><h2 style="font-size:1.4rem">Selected products</h2>
<p id="quote-empty">Your quote list is empty. <a href="{r}shop/">Browse the shop</a> and choose Add to quote on any product, or just tell us what you need.</p>
<ul class="quote-items" id="quote-items" hidden></ul><p class="hint">Your list is stored in this browser only.</p></div>
<div>{enquiry_form(r, heading="Request your quotation", interest="Buying radios")}</div></div></section>'''
    return layout("quote/", "Your Quote List | PTT Solutions", "Review the products you have chosen and request a quotation from PTT Solutions.", body, noindex=True, in_sitemap=False)

def delivery():
    r = "../"
    body = page_hero(r, [("Delivery, VAT & returns", None)], "Delivery, VAT and returns", "Clear terms before you buy.") + f'''
<section><div class="wrap narrow">
<h2>Prices and VAT</h2><p>Prices on this site are shown <strong>excluding VAT</strong>. VAT is added at the standard UK rate, currently 20 per cent. Product pages show the price including VAT as a guide; the final amount is confirmed at checkout or on your quotation.</p>
<h2>Delivery</h2>
<table class="spec"><tbody>
<tr><th scope="row">Online shop orders</th><td>Flat rate of {CO["shipping"]} pounds per order, charged at checkout on our online shop.</td></tr>
<tr><th scope="row">Quoted items, hire and larger orders</th><td>Delivery is confirmed on your quotation before you commit.</td></tr>
<tr><th scope="row">Delivery times</th><td>Depend on the product and current stock. Contact us to confirm availability and lead time, especially for items shown as out of stock.</td></tr>
<tr><th scope="row">Installation and on-site work</th><td>Arranged and quoted as part of the service.</td></tr>
</tbody></table>
<p class="hint">Please check your order carefully on delivery and contact us promptly about anything damaged, missing or incorrect.</p>
<h2>Returns and cancellations</h2><p>Orders placed through our online shop are covered by the shop's terms of use and trading terms. Please read them before you order: <a href="{CO["terms"]}" target="_blank" rel="noopener">terms of use</a> and <a href="{CO["trading"]}" target="_blank" rel="noopener">trading terms</a>. If you have a question about a return, call <a href="tel:{CO["phone_tel"]}">{CO["phone"]}</a> or email <a href="mailto:{CO["email"]}">{CO["email"]}</a>.</p>
<h2>Licensing</h2><p>Licence-free radios (PMR446) need no licence. Licensed business radios require an Ofcom licence, which is the responsibility of the user. We can advise on what applies to your use.</p>
<h2>Company</h2><p>{CO["name"]}, registered company number {CO["number"]}, {CO["street"]}, {CO["town"]}, {CO["county"]} {CO["postcode"]}.</p>
</div></section>'''
    return layout("delivery/", "Delivery, VAT and Returns | PTT Solutions", "Delivery charges, how VAT is shown, returns and licensing information for PTT Solutions two-way radio orders.", body, schema=[crumb_schema("delivery/", [("Delivery, VAT & returns", None)])], priority=0.4)

def faq_page():
    r = "../"
    body = page_hero(r, [("FAQ", None)], "Two-way radio questions answered", "Straight answers on licensing, digital and analogue, range, hire and pricing.") + f'<section><div class="wrap narrow">{faq_block(C.FAQS_GENERAL)}<p style="margin-top:2rem">Still have a question? <a href="{r}contact/">Speak to an expert</a>.</p></div></section>'
    return layout("faq/", "Two-Way Radio FAQ: Licences, Digital vs Analogue, Range | PTT Solutions", "Answers to common two-way radio questions: do you need a licence, digital versus analogue, range, hire, VAT and delivery.", body,
                  schema=[crumb_schema("faq/", [("FAQ", None)]), faq_schema(C.FAQS_GENERAL)], priority=0.6)

def privacy():
    r = "../"
    body = page_hero(r, [("Privacy", None)], "Privacy notice", "How PTT Solutions collects and uses personal information on this website.") + f'''
<section><div class="wrap narrow">
<p><strong>Last updated:</strong> {date.today().strftime("%d %B %Y")}</p>
<h2>Who we are</h2><p>{CO["name"]} (company number {CO["number"]}), {CO["street"]}, {CO["town"]}, {CO["county"]} {CO["postcode"]}, is the controller of personal information collected through this website. Contact: <a href="mailto:{CO["email"]}">{CO["email"]}</a> or <a href="tel:{CO["phone_tel"]}">{CO["phone"]}</a>.</p>
<h2>What we collect</h2><ul><li><strong>Enquiry details</strong>: name, email address, optional phone number and company, and the information you give about your requirement (sector, number of users, environment, location, intended use, and any products on your quote list).</li><li><strong>Messages you send us</strong> by email or telephone.</li></ul>
<p>We do not ask for payment details on this website. Purchases are completed on our online shop (see below).</p>
<h2>Why we use it, and our lawful basis</h2><p>We use your details to reply to your enquiry, prepare a quotation, supply goods or services you ask for, and keep records of that dealing. Our lawful bases are steps taken at your request before entering a contract, performing a contract, and our legitimate interests in running our business and responding to enquiries. Where law requires us to keep records (for example accounting records), we do so to meet our legal obligations.</p>
<h2>Who we share it with</h2><p>We do not sell your information. We may share it with service providers who help us run our business, such as email and website providers and delivery carriers, only as needed for those purposes. We may disclose information where the law requires it.</p>
<h2>How long we keep it</h2><p>We keep enquiry records only as long as needed to deal with your enquiry and any resulting order, and for a reasonable period afterwards in case you come back to us. Records we must keep by law are kept for the legally required period.</p>
<h2>Your quote list, cookies and storage</h2><p>If you use Add to quote, your selection is saved in your own browser (local storage) so it is still there when you return. It is not sent to us unless you submit an enquiry. This website does not set advertising or analytics cookies. If that changes, we will update this notice and ask for consent where required.</p>
<h2>Our online shop and other sites</h2><p>Purchases are completed on our online shop, which has its own <a href="{CO["privacy"]}" target="_blank" rel="noopener">privacy and cookie policy</a>. Links to other sites are covered by those sites' own notices.</p>
<h2>Your rights</h2><p>Under UK data protection law you can ask us for access to the personal information we hold about you, and ask us to correct it, erase it, restrict or object to our use of it, or provide it in a portable format, in the circumstances the law allows. To do so, contact us using the details above. If you are unhappy with how we handle your information you can complain to the Information Commissioner's Office at <a href="https://ico.org.uk/make-a-complaint/" target="_blank" rel="noopener">ico.org.uk</a>.</p>
<h2>Children</h2><p>This website is intended for business customers and is not aimed at children.</p>
<h2>Changes</h2><p>We may update this notice from time to time. The date at the top shows when it was last changed.</p>
</div></section>'''
    return layout("privacy/", "Privacy Notice | PTT Solutions", "How PTT Solutions collects and uses personal information from enquiries and orders on this website.", body, schema=[crumb_schema("privacy/", [("Privacy", None)])], priority=0.2)

def not_found():
    r = BASEPATH
    body = f'<section><div class="wrap narrow" style="text-align:center;padding:5rem 0"><span class="eyebrow">404</span><h1>Page not found</h1><p class="lead" style="margin-inline:auto">That page does not exist or has moved. Try the shop, or speak to us directly.</p><div class="cta-row" style="justify-content:center"><a class="btn btn-primary" href="{r}">Home</a><a class="btn btn-ghost" href="{r}shop/">Shop</a><a class="btn btn-ghost" href="{r}contact/">Contact</a></div></div></section>'
    return layout("404.html", "Page not found | PTT Solutions", "Page not found.", body, depth=0, root_override=r, noindex=True, in_sitemap=False)

# ----------------------------------------------------------------------------------- output
def write(path, content):
    full = os.path.join(ROOT, path) if path.endswith(".html") else os.path.join(ROOT, path, "index.html")
    if path == "": full = os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

def main():
    for d in ("shop", "industries", "services", "about", "contact", "delivery", "faq", "quote", "privacy", "src"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    out = [("", home()), ("shop/", shop_index()), ("industries/", industries_index()), ("services/", services_index()),
           ("about/", about()), ("contact/", contact()), ("delivery/", delivery()), ("faq/", faq_page()), ("quote/", quote_page()), ("privacy/", privacy()), ("404.html", not_found())]
    out += [(f"shop/{c[0]}/", category_page(c)) for c in C.CATEGORIES]
    out += [(f"shop/{p['slug']}/", product_page(p)) for p in PRODUCTS]
    out += [(f"industries/{i['slug']}/", industry_page(i)) for i in C.INDUSTRIES]
    out += [(f"services/{s['slug']}/", service_page(s)) for s in C.SERVICES]
    for path, content in out: write(path, content)
    today = date.today().isoformat()
    urls = "".join(f"<url><loc>{SITE_URL}/{p}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n" for p, pr in sorted(PAGES))
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    robots = "User-agent: *\nDisallow: /\n" if STAGING else f"User-agent: *\nAllow: /\nDisallow: /quote/\n\nSitemap: {SITE_URL}/sitemap.xml\n"
    open(os.path.join(ROOT, "robots.txt"), "w").write(robots)
    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    print(f"built {len(out)} pages; staging={STAGING}; site={SITE_URL}")

if __name__ == "__main__":
    main()
