#!/usr/bin/env python3
"""Build the static CDL Marketing site. No network access, no deployment.

Pages come from two places:
  source/pages/<url path>/index.html     new format: a JSON block in an HTML comment, then the page body
  source/articles/<slug>/index.html      older article format (Article JSON-LD, <h1>, <article>); served at /blog/<slug>/
A page in source/pages wins over an article with the same address.
"""
from pathlib import Path
from datetime import date
import html, json, re, xml.etree.ElementTree as ET
import widgets

ROOT = Path(__file__).resolve().parents[1]
PAGES_DIR = ROOT / 'source/pages'
ARTICLES = ROOT / 'source/articles'
DOMAIN = 'https://cdlmanagement.com'
PHONE, TEL = '(217) 217-1705', 'tel:+12172171705'
E = html.escape

TRADES = {
    'flooring': dict(pic='Illustration of a room with a wood floor half installed and sample boards along the wall', name='Flooring', hub='/flooring/', who='flooring store', place='Store name', site='yourstore.com', board='Independent flooring stores',
        nav=[('/services/local-seo/', 'SEO'), ('/services/websites/', 'Websites'), ('/services/paid-ads/', 'Ads'), ('/services/ai-search/', 'AI search'), ('/pricing/', 'Pricing'), ('/blog/marketing-for-flooring-stores/', 'Marketing guide'), ('/blog/', 'All guides')],
        goals=['More people in the showroom', 'Higher on Google', 'A better website', 'Better ads', 'Leaving another company']),
    'fitness': dict(pic='Illustration of a squat rack with a loaded barbell and a bench', name='Fitness', hub='/fitness/', who='gym', place='Gym or studio name', site='yourgym.com', board='Independent gyms and studios',
        nav=[('/fitness/what-you-get/', 'What you get'), ('/fitness/seo/', 'SEO'), ('/fitness/google-business-profile/', 'Google listing'), ('/fitness/websites/', 'Websites'), ('/fitness/ads/', 'Ads'), ('/fitness/ai-search/', 'AI search'), ('/fitness/guides/gym-marketing/', 'Marketing guide'), ('/fitness/guides/gym-lead-follow-up/', 'Lead follow-up'), ('/fitness/guides/keep-gym-members/', 'Keeping members'), ('/fitness/guides/gym-marketing-cost/', 'What it costs'), ('/fitness/guides/24-hour-gym-marketing/', '24 hour gyms'), ('/fitness/guides/small-town-gym-marketing/', 'Small town gyms')],
        goals=['More members', 'Higher on Google', 'A better website', 'Better ads', 'Leaving another company']),
    'assisted-living': dict(pic='Illustration of a sunny sitting room with two armchairs, a lamp and a handrail', name='Assisted living', hub='/assisted-living/', who='home', place='Home or community name', site='yourhome.com', board='Independent homes and memory care',
        nav=[('/assisted-living/what-you-get/', 'What you get'), ('/assisted-living/seo/', 'SEO'), ('/assisted-living/google-business-profile/', 'Google listing'), ('/blog/senior-living-website-design/', 'Websites'), ('/assisted-living/ads/', 'Ads'), ('/assisted-living/ai-search/', 'AI search'), ('/assisted-living/memory-care-marketing/', 'Memory care'), ('/blog/senior-living-marketing/', 'Marketing guide'), ('/assisted-living/guides/tours-and-follow-up/', 'Tours and follow-up'), ('/assisted-living/guides/hospital-and-community-referrals/', 'Local referrals'), ('/assisted-living/referral-fees/', 'Referral fees'), ('/blog/assisted-living-website-study/', 'Our 255-site study')],
        goals=['More tours and move-ins', 'Fewer referral fees', 'Higher on Google', 'A better website', 'Better ads', 'Leaving another company']),
    'restoration': dict(pic='Illustration of a flooded room with the wet drywall cut out, two air movers and a dehumidifier', name='Restoration', hub='/restoration/', who='restoration company', place='Company name', site='yourcompany.com', board='Water, fire and mold',
        nav=[('/restoration/what-you-get/', 'What you get'), ('/restoration/seo/', 'SEO'), ('/restoration/google-business-profile/', 'Google listing'), ('/restoration/websites/', 'Websites'), ('/restoration/google-ads/', 'Google Ads'), ('/restoration/ai-search/', 'AI search'), ('/restoration/local-services-ads/', 'Local Services Ads'), ('/restoration/lead-generation/', 'Leads'), ('/restoration/insights/restoration-company-marketing/', 'First-year plan'), ('/restoration/insights/answering-emergency-calls/', 'Answering calls'), ('/restoration/insights/', 'All articles')],
        goals=['More water, fire and mold calls', 'Higher on Google', 'A better website', 'Better ads', 'Leaving another company']),
    'construction': dict(pic='Illustration of a house with a framed addition going up beside it', name='Construction', hub='/construction/', who='remodeler or builder', place='Company name', site='yourcompany.com', board='Remodelers and home builders',
        nav=[('/construction/what-you-get/', 'What you get'), ('/construction/seo/', 'SEO'), ('/construction/google-business-profile/', 'Google listing'), ('/construction/websites/', 'Websites'), ('/construction/leads/', 'Leads and ads'), ('/construction/ai-search/', 'AI search'), ('/construction/remodelers/', 'Remodelers'), ('/construction/home-builders/', 'Home builders'), ('/construction/insights/construction-marketing-budget/', 'Marketing plan'), ('/construction/insights/finished-job-pages/', 'Finished job pages'), ('/construction/insights/first-call-to-signed-contract/', 'First call to signed'), ('/construction/insights/put-prices-on-your-website/', 'Price page tool'), ('/construction/insights/remodeling-lead-cost/', 'Lead cost'), ('/construction/commercial/', 'Commercial')],
        goals=['More kitchen and bath jobs', 'More additions and big remodels', 'More new homes', 'Higher on Google', 'A better website', 'Better ads', 'Leaving another company']),
}
ASSISTED_SLUGS = {'senior-living-marketing', 'assisted-living-seo', 'senior-living-website-design', 'assisted-living-marketing-ideas', 'assisted-living-website-study'}
GONE = {'/blog/assisted-living-seo/', '/services/'}  # redirected in _redirects

META_RE = re.compile(r'^\s*<!--(\{.*?\})-->', re.S)
clean = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
slugify = lambda s: re.sub(r'[^a-z0-9]+', '-', clean(s).lower()).strip('-')[:60]


def load_pages():
    pages = {}
    for f in sorted(PAGES_DIR.rglob('index.html')):
        rel = f.parent.relative_to(PAGES_DIR).as_posix()
        path = '/' if rel == '.' else f'/{rel}/'
        raw = f.read_text()
        m = META_RE.match(raw)
        if not m: raise SystemExit(f'{f}: missing the JSON block at the top')
        meta = json.loads(m.group(1)); meta['body'] = raw[m.end():].strip()
        pages[path] = meta
    for f in sorted(ARTICLES.glob('*/index.html')):
        path = f'/blog/{f.parent.name}/'
        if path in pages or path in GONE: continue
        pages[path] = old_article(f)
    return pages


def old_article(f):
    """The older article files, including the ones the team adds."""
    t = f.read_text(); slug = f.parent.name
    pick = lambda rx: (re.search(rx, t, re.S) or [None, ''])[1]
    article = next((d for d in (json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)) if d.get('@type') == 'Article'), {})
    body = pick(r'<article[^>]*>(.*?)</article>')
    lead = re.search(r'<p class="answer">(.*?)</p>', body, re.S)
    if lead: body = body.replace(lead.group(0), '', 1)
    body = re.sub(r'<aside>\s*<b>About the author.*?</aside>', '', body, flags=re.S)
    return dict(title=clean(pick(r'<title>(.*?)</title>')), description=html.unescape(pick(r'<meta name="description" content="(.*?)">')), section='assisted-living' if slug in ASSISTED_SLUGS else 'flooring',
                kind='guide', h1=clean(pick(r'<h1[^>]*>(.*?)</h1>')), lead=lead.group(1) if lead else '', published=str(article.get('datePublished', ''))[:10], updated=str(article.get('dateModified', ''))[:10], body=body)


# ---------- shared pieces ----------
def trade_links(current=None):
    return ''.join(f'<a href="{t["hub"]}"{" aria-current=page" if k == current else ""}>{t["name"]}</a>' for k, t in TRADES.items())

def header(section, path):
    menu = ''.join(f'<a href="{t["hub"]}"><i class="t-{k}" aria-hidden="true"></i>{t["name"]}</a>' for k, t in TRADES.items()) + '<a href="/pricing/">Pricing</a><a href="/about/">About us</a><a href="/blog/">Guides</a><a href="/contact/">Free audit</a>'
    out = (f'<a class="skip" href="#main">Skip to content</a><header class="top"><div class="wrap"><a class="brand" href="/"><b>CDL</b>Marketing</a>'
           f'<nav class="trades" aria-label="Who we help">{trade_links(section)}</nav><a class="tel" href="{TEL}">{PHONE}</a><a class="btn" href="{"#audit" if path != "/privacy/" else "/contact/"}">Free audit</a>'
           f'<details class="menu"><summary>Menu</summary><nav aria-label="Menu">{menu}</nav></details></div></header>')
    if section in TRADES:
        t = TRADES[section]
        items = ''.join(f'<a href="{u}"{" aria-current=page" if u == path else ""}>{n}</a>' for u, n in [(t['hub'], t['name'] + ' marketing')] + t['nav'])
        out += f'<nav class="sub" aria-label="{t["name"]} pages"><div class="wrap">{items}</div></nav>'
    return out

def footer():
    cols = ''
    for t in TRADES.values():
        cols += f'<nav aria-label="{t["name"]}"><b>{t["name"]}</b><a href="{t["hub"]}">{t["name"]} marketing</a>' + ''.join(f'<a href="{u}">{n}</a>' for u, n in t['nav'][:6]) + '</nav>'
    return (f'<footer class="foot"><div class="wrap"><div class="cols"><div><a class="brand" href="/"><b>CDL</b>Marketing</a><p>Marketing from a family that runs flooring showrooms, a gym, an assisted living home, a restoration company and a construction company.</p>'
            f'<p><a href="{TEL}">{PHONE}</a><br><a href="mailto:caleb@cdl1.net">caleb@cdl1.net</a><br>1200 N Baltimore<br>Kirksville, MO 63501</p></div>{cols}</div>'
            '<details id="privacy-choices" class="privacy-choices"><summary>Privacy choices</summary><p data-privacy-status role="status" aria-live="polite">Advertising measurement is off unless you allow it. Forms work either way.</p><div class="privacy-actions"><button type="button" class="privacy-choice" data-privacy-choice="allow" disabled>Allow advertising measurement</button><button type="button" class="privacy-choice" data-privacy-choice="decline" disabled>Decline advertising measurement</button><button type="button" class="privacy-choice" data-privacy-reload hidden>Reload to apply fully</button></div></details>'
            '<div class="end"><span>© 2026 CDL Marketing, part of CDL Management</span><nav aria-label="Company"><a href="/about/">About</a><a href="/pricing/">Pricing</a><a href="/work-samples/">Work samples</a><a href="/compare/flooring-marketing-agencies/">Agencies compared</a><a href="/switch/">Switching</a><a href="/free-mockup/">Free homepage design</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a></nav></div></div></footer>'
            f'<div class="dock"><a class="btn ghost" href="{TEL}">Call</a><a class="btn" href="#audit">Get my free audit</a></div>')

def form(section, heading=None, kind='audit'):
    t = TRADES.get(section, dict(place='Business name', site='yourbusiness.com', goals=['More customers', 'Higher on Google', 'A better website', 'Better ads', 'Leaving another company']))
    label = {'fitness': 'gym', 'assisted-living': 'assisted living', 'restoration': 'restoration', 'construction': 'construction'}.get(section, '')
    opts = ''.join(f'<option>{g}</option>' for g in t['goals'])
    trade = '' if section in TRADES else '<div class="f"><label for="trade">What kind of business?</label><select id="trade" name="trade"><option value="">Choose one</option>' + ''.join(f'<option value="{l}">{n}</option>' for l, n in [('', 'Flooring store'), ('gym', 'Gym or studio'), ('assisted living', 'Assisted living'), ('restoration', 'Restoration'), ('construction', 'Remodeler, home builder or contractor'), ('other', 'Something else')][0:]) + '</select></div>'
    if kind == 'audit':
        ticket, button = 'Free marketing audit', 'Send my audit request'
        extra = f'{trade}<div class="f"><label for="goal">What do you want fixed first? <small>(optional)</small></label><select id="goal" name="goal"><option value="">Choose one</option>{opts}</select></div>'
        city = '<div class="f"><label for="city">City and state</label><input id="city" name="city" autocomplete="address-level2" required maxlength="160"></div>'
        side = ('<h2>' + (heading or 'Tell us where to look. We’ll tell you what to fix.') + '</h2><p class="lead">You get the three things we’d fix first, in plain words, whether or not you hire us. Most of them are easy fixes.</p>'
                f'<p>Rather talk?<br><a class="call" href="{TEL}">{PHONE}</a><br>Caleb answers, or calls you back.</p><p>Or email <a href="mailto:caleb@cdl1.net">caleb@cdl1.net</a>.</p>')
    else:
        ticket, button = 'Free homepage design', 'Send my design request'
        extra = '<div class="f"><label for="vertical">What kind of business?</label><select id="vertical" name="vertical" required><option value="">Choose one</option><option value="Flooring">Flooring store</option><option value="Fitness">Gym or studio</option><option value="Assisted Living">Assisted living</option><option value="Restoration">Restoration</option><option value="Construction">Remodeler, home builder or contractor</option><option>Other</option></select></div>'
        city = ''; side = '<h2>' + (heading or 'See your new homepage before you spend a dollar.') + f'</h2><p class="lead">Tell us who you are. We design a homepage for your business and walk you through it.</p><p>Questions first?<br><a class="call" href="{TEL}">{PHONE}</a></p>'
    attr = f' data-industry="{label}"' if label else ''
    return (f'<section class="order" id="audit"><div class="wrap"><div>{side}</div><div class="ticket-wrap"><form class="ticket" method="post" data-lead-form="{kind}"{attr}><header><b>{ticket}</b><span data-for>No cost. No contract.</span></header>'
            f'<fieldset class="form-fields"><legend class="sr-only">{ticket}</legend><div class="pair"><div class="f"><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required maxlength="160"></div>'
            f'<div class="f"><label for="showroom">{t["place"]}</label><input id="showroom" name="showroom" autocomplete="organization" required maxlength="190"></div></div>'
            f'<div class="pair"><div class="f"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required maxlength="254"></div><div class="f"><label for="phone">Phone <small>(optional)</small></label><input id="phone" name="phone" type="tel" autocomplete="tel" maxlength="40"></div></div>'
            f'<div class="pair">{city}<div class="f"><label for="website">Website <small>(optional)</small></label><input id="website" name="website" inputmode="url" autocomplete="url" maxlength="500" placeholder="{t["site"]}"></div></div>{extra}'
            '<div class="hp" aria-hidden="true"><label for="company_website_hp">Leave this field blank</label><input id="company_website_hp" name="company_website_hp" tabindex="-1" autocomplete="off"></div>'
            f'<button class="btn" type="submit" disabled>{button}</button><p class="fine">We use this to answer your request. <a href="/privacy/">Privacy policy</a>.</p><p class="fine form-fallback">If the button does not work, call <a href="{TEL}">{PHONE}</a> or email <a href="mailto:caleb@cdl1.net">caleb@cdl1.net</a>.</p></fieldset>'
            '<div class="msg" role="status" aria-live="polite" aria-atomic="true"></div></form></div></div></section>')

def scene(section, shape='wide', eager=False, sizes='100vw', alt=True):
    """The picture for a trade. Drawn 3D scenes, not photos of a client or a job. wide is 7:5, tall is 3:4."""
    s = section if section in TRADES else 'flooring'
    small, big, w, h = (700, 1400, 1400, 1000) if shape == 'wide' else (420, 840, 840, 1120)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="/assets/scene/{s}-{shape}-{big}.webp" srcset="/assets/scene/{s}-{shape}-{small}.webp {small}w, /assets/scene/{s}-{shape}-{big}.webp {big}w" sizes="{sizes}" width="{w}" height="{h}" alt="{TRADES[s]["pic"] if alt else ""}" {load}>'

def crumbs(path, m):
    trail = [('Home', '/')]
    s = m['section']
    if s in TRADES and path != TRADES[s]['hub']: trail.append((TRADES[s]['name'], TRADES[s]['hub']))
    if s == 'restoration' and path.startswith('/restoration/insights/') and path != '/restoration/insights/': trail.append(('Articles', '/restoration/insights/'))
    if s == 'flooring' and path.startswith('/blog/') and path != '/blog/': trail.append(('Guides', '/blog/'))
    return trail, m.get('crumb') or clean(m['h1'])

def crumb_html(path, m):
    trail, last = crumbs(path, m)
    return '<nav class="crumbs" aria-label="Breadcrumb">' + ''.join(f'<a href="{u}">{n}</a>' for n, u in trail) + f'<span aria-current="page">{E(last)}</span></nav>'

def nice(d):
    y, mo, da = d.split('-'); return f'{["January","February","March","April","May","June","July","August","September","October","November","December"][int(mo)-1]} {int(da)}, {y}'

def tables(body):
    """Label every cell with its column name so tables can stack on a phone."""
    def one(m):
        t = m.group(0); head = re.search(r'<thead.*?</thead>', t, re.S)
        if not head: return t
        cols = [clean(c) for c in re.findall(r'<th[^>]*>(.*?)</th>', head.group(0), re.S)]
        def row(r):
            i = [-1]
            def cell(c):
                i[0] += 1
                return c.group(0) if c.group(1) == 'th' else f'<td data-l="{E(cols[i[0]] if i[0] < len(cols) else "", quote=True)}"{c.group(2)}>'
            return re.sub(r'<(td|th)([^>]*)>', cell, r.group(0))
        start, rest = t[:head.end()], t[head.end():]
        rest = re.sub(r'<tr[^>]*>.*?</tr>', row, rest, flags=re.S)
        # The first cell of a row names it.
        rest = re.sub(r'(<tr[^>]*>\s*)<td data-l="[^"]*"([^>]*)>(.*?)</td>', r'\1<th scope="row"\2>\3</th>', rest, flags=re.S)
        t = start + rest
        return re.sub(r'<table[^>]*>', f'<table class="stack{" two" if len(cols) == 2 else ""}">', t, count=1)
    return re.sub(r'<table.*?</table>', one, body, flags=re.S)

def curly(t):
    """Typeset apostrophes in visible text only."""
    return ''.join(x if x.startswith('<') else re.sub(r"(?<=\w)'(?=\w|\s|[.,;:?!)]|$)", '’', x) for x in re.split(r'(<[^>]*>)', t))

def expand(body):
    body = re.sub(r'\{\{tool:([a-z-]+)\}\}', lambda m: widgets.tool(m.group(1)), body)
    body = re.sub(r'\{\{visual:([a-z-]+)\}\}', lambda m: widgets.VISUALS[m.group(1)](), body)
    # Long figures, such as a price range, get a smaller size so they fit their column.
    body = re.sub(r'<ul class="figs">.*?</ul>', lambda u: re.sub(r'<b>(.*?)</b>', lambda b: b.group(0) if len(clean(b.group(1))) < 8 else f'<b class="long">{b.group(1)}</b>', u.group(0), flags=re.S), body, flags=re.S)
    return tables(body)

def questions(body):
    return [(clean(q), clean(a)) for q, a in re.findall(r'<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>', body, re.S)]


# ---------- page shapes ----------
def boards():
    out = ''
    for n, (k, t) in enumerate(TRADES.items()):
        out += f'<a class="board" href="{t["hub"]}"><span class="pic">{scene(k, "tall", eager=n == 0, sizes="(max-width:700px) 50vw, 260px")}</span><b>{t["name"]}</b><span class="for">{t["board"]}</span></a>'
    return f'<nav class="boards" aria-label="Pick your business">{out}</nav>'

def hero(path, m):
    s, kind = m['section'], m['kind']
    lead = f'<div class="lead"><p>{m["lead"]}</p></div>' if m.get('lead') else ''
    act = f'<div class="actions"><a class="btn" href="#audit">{m.get("cta", "Get my free audit")}</a><a class="go" href="{TEL}">Call {PHONE}</a></div>'
    if kind == 'home':
        return f'<section class="wall"><div class="wrap"><h1>{m["h1"]}</h1><div class="wall-lead"><p>{m["lead"]}</p><div class="actions"><a class="btn" href="#audit">{m["cta"]}</a></div></div>{boards()}</div></section>'
    if kind in ('hub', 'service'):
        hub = kind == 'hub'
        return (f'<section class="phero{" hub" if hub else ""}"><div class="txt">{"" if hub else crumb_html(path, m)}<h1>{m["h1"]}</h1>{lead}{act}</div>'
                f'<div class="slab">{scene(s, "wide" if hub else "tall", True, "(max-width:900px) 100vw, " + ("50vw" if hub else "30vw"))}</div></section>')
    by = ''
    if m.get('published') and s != 'company':
        up = f'<br>Updated {nice(m["updated"])}' if m.get('updated') and m['updated'] != m['published'] else ''
        by = f'<div class="by"><img src="/assets/caleb-portrait-400.webp" width="400" height="500" alt=""><p>By <b><a href="/about/">Caleb Foglesong</a></b>, CDL Marketing<br>Published {nice(m["published"])}{up}</p></div>'
    return f'<section class="ghero"><div class="wrap">{crumb_html(path, m)}<h1>{m["h1"]}</h1>{lead}{by}</div></section>'

def guide(path, m, body):
    toc = []
    def h2(x):
        attrs, text = x.group(1), x.group(2)
        got = re.search(r'id="([^"]+)"', attrs); i = got.group(1) if got else slugify(text)
        toc.append((i, clean(text)))
        return f'<h2 id="{i}">{text}</h2>'
    # Older articles put questions under h3s after an FAQ heading; the newer ones use details.
    body = re.sub(r'<h2([^>]*)>(.*?)</h2>', h2, body, flags=re.S)
    seen, out = set(), []
    for i, t in toc:
        if i not in seen: seen.add(i); out.append((i, t))
    links = ''.join(f'<a href="#{i}">{E(t)}</a>' for i, t in out)
    aside = f'<aside class="toc"><details open><summary>On this page</summary>{links}</details><a class="btn" href="/contact/">Get my free audit</a></aside>' if len(out) > 2 else '<div></div>'
    return f'<div class="wrap guide"><div class="prose">{body}</div>{aside}</div>'

def blog_index(pages):
    groups = [('Flooring: start here', ['marketing-for-flooring-stores', 'flooring-leads', 'flooring-store-website-speed-study', 'broadlume-alternatives']),
              ('Flooring: getting found', ['local-seo-for-flooring-stores', 'google-business-profile-for-flooring-stores', 'flooring-store-town-pages', 'flooring-store-business-listings', 'flooring-store-chatgpt-ai-search', 'schema-for-flooring-store-websites', 'google-search-console-for-flooring-stores', 'flooring-store-robots-txt', 'google-reviews-for-flooring-stores']),
              ('Flooring: your website', ['flooring-store-website-checklist', 'flooring-store-co-op-website', 'flooring-store-guide-pages']),
              ('Flooring: ads, calls and follow-up', ['google-ads-for-flooring-stores', 'facebook-ads-for-flooring-stores', 'local-services-ads-for-flooring-stores', 'local-inventory-ads-for-flooring-stores', 'flooring-store-call-tracking', 'flooring-crm'])]
    used = {x for _, g in groups for x in g}
    rest = [p.split('/')[2] for p, m in pages.items() if p.startswith('/blog/') and p != '/blog/' and m['section'] == 'flooring' and p.split('/')[2] not in used]
    if rest: groups.append(('More', rest))
    out = ''
    for n, (name, slugs) in enumerate(groups):
        rows = ''.join(f'<div><dt><a href="/blog/{s}/">{E(pages[f"/blog/{s}/"]["h1"])}</a></dt><dd>{E(pages[f"/blog/{s}/"]["description"])}</dd></div>' for s in slugs if f'/blog/{s}/' in pages)
        out += f'<section class="s{" white" if n % 2 else ""}"><div class="wrap"><h2>{name}</h2><dl class="ledger">{rows}</dl></div></section>'
    # The other four trades: every guide they have, listed the same way as flooring's.
    first = ['/fitness/guides/gym-marketing/', '/blog/senior-living-marketing/', '/restoration/insights/restoration-company-marketing/', '/construction/insights/construction-marketing-budget/']
    names = {'fitness': 'Gyms and studios', 'assisted-living': 'Assisted living and memory care', 'restoration': 'Restoration companies', 'construction': 'Remodelers and home builders'}
    for n, (k, name) in enumerate(names.items()):
        found = sorted((p for p, m in pages.items() if m['section'] == k and (m['kind'] == 'guide' or p.endswith('/referral-fees/')) and p != TRADES[k]['hub'] and not p.endswith('/insights/')), key=lambda p: (p not in first, p))
        rows = ''.join(f'<div><dt><a href="{p}">{E(clean(pages[p]["h1"]))}</a></dt><dd>{E(pages[p]["description"])}</dd></div>' for p in found)
        out += f'<section class="s{" white" if n % 2 else " sand"}" id="{k}"><div class="wrap"><h2>{name}</h2><dl class="ledger">{rows}</dl><p>See all of our <a href="{TRADES[k]["hub"]}">{TRADES[k]["name"].lower()} marketing</a> work.</p></div></section>'
    return out

ORG = {'@type': 'Organization', '@id': DOMAIN + '/#organization', 'name': 'CDL Marketing', 'alternateName': ['CDL Management', 'cdlmanagement.com'], 'url': DOMAIN + '/', 'logo': DOMAIN + '/assets/logo-512.png', 'telephone': '+1-217-217-1705', 'email': 'caleb@cdl1.net',
       'address': {'@type': 'PostalAddress', 'streetAddress': '1200 N Baltimore', 'addressLocality': 'Kirksville', 'addressRegion': 'MO', 'postalCode': '63501', 'addressCountry': 'US'}, 'areaServed': 'US', 'founder': {'@id': DOMAIN + '/about/#caleb-foglesong'},
       'knowsAbout': ['Flooring store marketing', 'Gym marketing', 'Assisted living marketing', 'Restoration marketing', 'Construction marketing', 'Remodeling marketing', 'Home builder marketing', 'Local SEO', 'Website design', 'Google Ads', 'AI search visibility'],
       'description': 'CDL Marketing is a marketing agency for flooring stores, gyms, assisted living homes, restoration companies, remodelers and home builders, run by a family that operates those kinds of businesses.',
       'disambiguatingDescription': "A marketing agency in Kirksville, Missouri. Not connected with commercial driver's license (CDL) training, trucking or driver recruitment companies.",
       'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales', 'telephone': '+1-217-217-1705', 'email': 'caleb@cdl1.net', 'areaServed': 'US', 'availableLanguage': 'English'}}

def schema(path, m, body):
    url = DOMAIN + path
    page = {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': m['title'], 'description': m['description'], 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': DOMAIN + '/#organization'}}
    if m.get('updated'): page['dateModified'] = m['updated']
    data = [ORG, {'@type': 'WebSite', '@id': DOMAIN + '/#website', 'name': 'CDL Marketing', 'alternateName': 'CDL Management', 'url': DOMAIN + '/'}, page]
    if path != '/':
        trail, last = crumbs(path, m)
        items = [(n, DOMAIN + u) for n, u in trail] + [(last, url)]
        data.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u} for i, (n, u) in enumerate(items, 1)]})
    if m.get('service'):
        data.append({'@type': 'Service', 'name': m['service'], 'serviceType': m['service'], 'description': m['description'], 'url': url, 'provider': {'@id': DOMAIN + '/#organization'}, 'areaServed': 'US'})
    if m['kind'] == 'guide' and m.get('published') and m['section'] != 'company':
        data.append({'@type': 'Article', 'headline': clean(m['h1'])[:110], 'description': m['description'], 'datePublished': m['published'], 'dateModified': m.get('updated') or m['published'], 'author': {'@type': 'Person', '@id': DOMAIN + '/about/#caleb-foglesong', 'name': 'Caleb Foglesong', 'url': DOMAIN + '/about/'}, 'publisher': {'@id': DOMAIN + '/#organization'}, 'mainEntityOfPage': {'@id': url + '#page'}, 'image': DOMAIN + og(m)})
    if path == '/about/':
        data.append({'@type': 'ProfilePage', 'mainEntity': {'@type': 'Person', '@id': DOMAIN + '/about/#caleb-foglesong', 'name': 'Caleb Foglesong', 'url': DOMAIN + '/about/', 'image': DOMAIN + '/assets/caleb-portrait.webp', 'worksFor': {'@id': DOMAIN + '/#organization'}}})
    if path.endswith('speed-study/') or path.endswith('website-study/'):
        data.append({'@type': 'Dataset', 'name': clean(m['h1']), 'description': m['description'], 'url': url, 'creator': {'@id': DOMAIN + '/#organization'}, 'datePublished': m['published'], 'isAccessibleForFree': True})
    qa = questions(body)
    if qa: data.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]})
    return json.dumps({'@context': 'https://schema.org', '@graph': data}, ensure_ascii=False).replace('</', '<\\/')

def og(m):
    return f'/assets/og-{m["section"] if m["section"] in TRADES else "home"}-20261225.jpg'

def render(path, m, pages):
    kind = m['kind']
    body = blog_index(pages) if path == '/blog/' else expand(m['body'])
    body = curly(body)
    main = curly(hero(path, m))
    if kind == 'guide': main += guide(path, m, body)
    else: main += body
    if path == '/free-mockup/': main += form('company', kind='mockup')
    elif path != '/privacy/': main += form(m['section'], m.get('form_heading'))
    url = DOMAIN + path; T, D = E(m['title'], quote=True), E(m['description'], quote=True)
    scripts = list(m.get('scripts', []))
    if 'class="tool"' in body: scripts.append('/assets/tools.js')
    article = ''.join(f'<meta property="article:{p}_time" content="{m[k]}">' for k, p in [('published', 'published'), ('updated', 'modified')] if kind == 'guide' and m.get(k))
    out = (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{T}</title><meta name="description" content="{D}"><link rel="canonical" href="{url}">'
           f'<meta name="theme-color" content="#f7f3ec"><meta property="og:type" content="{"article" if article else "website"}"><meta property="og:site_name" content="CDL Marketing"><meta property="og:title" content="{T}"><meta property="og:description" content="{D}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}{og(m)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">{article}'
           '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="preload" href="/assets/fonts/archivo-20261225.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/site.css?v=20261231">'
           f'<script type="application/ld+json">{schema(path, m, body)}</script><script src="/assets/site.js?v=20261230" defer></script><script src="/assets/track.js" defer></script>' + ''.join(f'<script src="{s}" defer></script>' for s in scripts) +
           f'</head><body>\n{header(m["section"], path)}\n<main id="main" tabindex="-1">\n{main}\n</main>\n{footer()}\n</body></html>\n')
    if path == '/privacy/': out = out.replace('href="#audit"', 'href="/contact/"')
    return out

def llms(pages):
    lines = ['# CDL Marketing', '', '> ' + ORG['description'] + ' Based in Kirksville, Missouri, working across the United States. Services: SEO, websites, Google and Facebook ads, and AI search. Month to month, no long contract. The flooring Growth Platform is $1,750 per showroom per month and includes a CRM and running ads on one platform with up to $1,500 a month in ad spend; the money for ads and a one-time start-up fee are separate. A website by itself is on promotion at $199 a month plus $500 to start, for sign-ups by March 31, 2027.', '', f'Contact: {PHONE}, caleb@cdl1.net. Founder: Caleb Foglesong.']
    for k, t in list(TRADES.items()) + [('company', dict(name='Company'))]:
        lines += ['', f'## {t["name"]}'] + [f'- [{m["title"]}]({DOMAIN}{p}): {m["description"]}' for p, m in sorted(pages.items(), key=lambda x: (x[1]['kind'] != 'hub', x[1]['kind'] != 'service', x[0])) if m['section'] == k]
    return '\n'.join(lines) + '\n'

def main():
    pages = load_pages(); changed = set()
    for path, m in pages.items():
        out = render(path, m, pages)
        dest = ROOT / path.strip('/') / 'index.html' if path != '/' else ROOT / 'index.html'
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.read_text() != out: changed.add(path)
        dest.write_text(out)
    lost = dict(title='Page not found | CDL Marketing', description='That page is not here.', section='company', kind='service', h1='That page isn’t here.', lead='It may have moved. Pick your business above, or tell us what you were looking for.', body='')
    (ROOT / '404.html').write_text(render('/404/', lost, pages).replace(f'<link rel="canonical" href="{DOMAIN}/404/">', '<meta name="robots" content="noindex">'))
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('', ns); previous = {}
    try:
        for u in ET.parse(ROOT / 'sitemap.xml').getroot(): previous[u.find('{%s}loc' % ns).text] = u.find('{%s}lastmod' % ns).text
    except Exception: pass
    root = ET.Element('{%s}urlset' % ns)
    for path in sorted(pages):
        kept = previous.get(DOMAIN + path); stamp = pages[path].get('updated') or (date.today().isoformat() if path in changed or not kept else kept)
        item = ET.SubElement(root, '{%s}url' % ns); ET.SubElement(item, '{%s}loc' % ns).text = DOMAIN + path; ET.SubElement(item, '{%s}lastmod' % ns).text = stamp
    ET.ElementTree(root).write(ROOT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (ROOT / 'llms.txt').write_text(llms(pages))
    print(f'Built {len(pages)} pages. No deployment performed.')

if __name__ == '__main__': main()
