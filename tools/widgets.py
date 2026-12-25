"""Calculators and drawn pictures used by the page builder. Pure HTML and SVG; tools.js adds the math."""

def field(name, label, value, hint='', prefix=''):
    small = f'<small>{hint}</small>' if hint else ''
    return f'<label>{label}{small}<input name="{name}" inputmode="decimal" value="{value}" autocomplete="off"></label>'

def calc(kind, fields, outs, note=''):
    o = ''.join(f'<div><b data-out="{k}">...</b><span>{t}</span></div>' for k, t in outs)
    n = f'<p>{note}</p>' if note else ''
    return f'<div class="tool" data-calc="{kind}"><form>{"".join(fields)}</form><div class="out" aria-live="polite">{o}{n}</div></div>'

SHORTLIST = [
    ('The first screen says what you build and where.', 'say what you build and the area you cover at the top of the home page.'),
    ('There is a page for each kind of building you want more of.', 'add a page for the building type you want most.'),
    ('Finished jobs have their own pages with size, location and photos.', 'give your best finished job its own page.'),
    ('Each job page says how it was delivered: bid, negotiated or design-build.', 'add the delivery method to every project page.'),
    ('The people who run the work are shown by name.', 'show the owner, the project managers and the superintendents.'),
    ('Licenses, bonding and insurance are easy to find.', 'put licenses, bonding and insurance on one page.'),
    ('There is a capability statement to open or download.', 'add a capability statement, both as a page and as a PDF.'),
    ('It works and loads fast on a phone.', 'test the home page at pagespeed.web.dev and fix the photos first.'),
    ('There is a page for subs and suppliers.', 'add a page that tells subs how to get on your bid list.'),
    ('A real person, phone number and email are on every page.', 'put a name, a phone number and an email on every page.'),
]

def tool(name):
    if name == 'lead-cost':
        return calc(name, [
            field('ticket', 'Average sold job', 5000, 'In dollars. Example number.'),
            field('margin', 'Gross margin %', 35, 'What is left after product and labor.'),
            field('share', 'Share of margin for marketing %', 15, 'What you are willing to spend to win a job.'),
            field('close', 'Leads you turn into jobs %', 25, 'Out of 100 real leads.')],
            [('lead', 'the most one lead is worth to you'), ('job', 'the most you can spend to win one job')],
            'The numbers shown are examples. Type in your own. Nothing you type leaves this page.')
    if name == 'gym-members':
        return calc(name, [
            field('dues', 'Monthly dues', 45, 'Example number.'),
            field('months', 'Months a member stays', 17, 'The median at independent clubs, HFA, Dec 2026.'),
            field('fee', 'Marketing fee a month', 1000, 'Whoever you pay. Example number.'),
            field('ads', 'Ad spend a month', 500, 'Paid to Google or Facebook.')],
            [('need', 'new members a month cover the marketing, over their whole stay'), ('worth', 'in dues from one member')],
            'Counts dues only, before what it costs you to serve a member. Nothing you type leaves this page.')
    if name == 'gym-market':
        return calc(name, [
            field('people', 'People age 6 and up within your drive time', 10000, 'City population is a fair start.'),
            field('gyms', 'Gyms sharing that area, yours included', 3)],
            [('members', 'gym members the whole area can hold at the national rate'), ('each', 'each, if every gym got an equal share')],
            'Uses the national rate: 26.1% of people age 6 and up belonged to a gym in 2025 (HFA, Apr 2026). Treat it as an upper guide.')
    if name == 'referral-fee':
        return calc(name, [
            field('rent', "First month's rent", 6200, 'National median, CareScout, 2025.'),
            field('moves', 'Move-ins a year from the referral site', 4, 'Example number.')],
            [('low', 'for one move-in'), ('year', 'a year')],
            'Uses 88% to 120% of the first month, the range in A Place for Mom’s Arizona disclosure. Your own contract is the final word.')
    if name == 'ad-breakeven':
        return calc(name, [
            field('ads', 'Ad spend a month', 1500, 'Example number.'),
            field('lead', 'Cost of one lead', 74, 'LocaliQ median for elder and home care, 2026.'),
            field('ratio', 'Leads it takes to get one move-in', 20, 'Use your own count.'),
            field('rent', "First month's rent", 6200, 'National median, CareScout, 2025.')],
            [('move', 'in ad spend for one move-in'), ('fee', 'for the same move-in through a referral site'), ('spend', 'move-ins a month from that ad spend')],
            'Ad spend only, before management. Nothing you type leaves this page.')
    if name == 'call-value':
        return calc(name, [
            field('job', 'Average job', 4000, 'Example number.'),
            field('margin', 'Gross margin %', 45, 'Example number.'),
            field('share', 'Share of margin for marketing %', 20),
            field('close', 'Real calls that become jobs %', 35, 'Example number.'),
            field('calls', 'Calls a month', 40, 'Example number.'),
            field('answer', 'Calls a person answers %', 55, '99 Calls measured 55.2% in water damage, 2025 to 2026.')],
            [('call', 'the most one call is worth to you'), ('missed', 'in gross profit a month behind the calls nobody answered')],
            'Assumes a missed call would have closed like an answered one. Nothing you type leaves this page.')
    if name == 'bid-math':
        return calc(name, [
            field('jobs', 'Jobs you want to win this year', 6, 'Example number.'),
            field('win', 'Win rate %', 20, 'Hard bid 10 to 20. Private 15 to 25. Negotiated 30 to 50. ConstructConnect, Aug 2026.'),
            field('price', 'What it costs you to price one job', 4000, 'Estimator time, plans, sub calls. Example number.')],
            [('bids', 'jobs you have to price'), ('cost', 'spent on estimating'), ('per', 'of estimating behind each win')],
            'Move the win rate from 20 to 40 and watch the middle number. That is the case for getting invited instead of bidding cold.')
    if name == 'speed-check':
        return ('<div class="tool" data-speed><div class="in"><label>Your phone score, 0 to 100<small>Free from Google: open <a href="https://pagespeed.web.dev/">pagespeed.web.dev</a>, type in your site, read the phone result.</small>'
                '<input inputmode="numeric" value="66" autocomplete="off"></label></div><div class="out" aria-live="polite"><div><b data-out="big">Top half</b><span data-out="text"></span></div>'
                '<p>Compared with 831 independent flooring store home pages, tested Nov 17 to 18, 2026. <a href="/blog/flooring-store-website-speed-study/">See the study</a>.</p></div></div>')
    if name == 'shortlist':
        rows = ''.join(f'<label><input type="checkbox" data-fix="{fix}"><span>{q}</span></label>' for q, fix in SHORTLIST)
        return f'<div class="tool" data-shortlist><fieldset class="pick"><legend class="sr-only">Website checks</legend>{rows}</fieldset><div class="out" aria-live="polite"><div><b data-out="big">0 of 10</b><span data-out="text"></span></div></div></div>'
    if name == 'capability':
        def t(n, l, p, area=False):
            return f'<label>{l}<textarea name="{n}" placeholder="{p}" rows="3"></textarea></label>' if area else f'<label>{l}<input name="{n}" placeholder="{p}" autocomplete="off"></label>'
        return ('<div class="tool" data-capability><form class="noprint">'
                + t('company', 'Company name', 'Sample Builders, Inc.') + t('line', 'What you build, for whom, where', 'Commercial general contractor for clinics, offices and schools within 100 miles of Columbus')
                + t('core', 'What you do best (one per line)', 'Ground-up commercial&#10;Tenant finish and remodels&#10;Design-build', True)
                + t('diff', 'What makes you different (one per line)', 'Own crews for concrete and framing&#10;Superintendent on site every day', True)
                + t('jobs', 'Past projects: name, size, year (one per line)', 'Medical office, 8,400 sq ft, 2025&#10;School addition, 22,000 sq ft, 2024', True)
                + t('facts', 'Company facts (one per line)', 'Founded 1998&#10;Bonding: $5M single, $12M total&#10;NAICS 236220&#10;UEI if you do public work', True)
                + t('contact', 'Who to call', 'Pat Example, 555-0100, pat@example.com')
                + '</form><div class="sheet"><h4 data-from="company"></h4><p data-from="line"></p><div class="two"><div><h5>Core competencies</h5><ul data-from="core"></ul></div><div><h5>What sets us apart</h5><ul data-from="diff"></ul></div></div><h5>Past performance</h5><ul data-from="jobs"></ul><div class="two"><div><h5>Company data</h5><ul data-from="facts"></ul></div><div><h5>Contact</h5><p data-from="contact"></p></div></div></div>'
                '<div class="toolbar noprint"><button type="button" class="btn" data-print>Print or save as PDF</button><button type="button" class="btn ghost" data-copy>Copy the text</button></div></div>')
    raise KeyError('no tool named ' + name)

def year_grid():
    """365 days, 12 of them filled: what one edit a month looks like."""
    days = [31,28,31,30,31,30,31,31,30,31,30,31]
    blank, hit = [], []
    for m, n in enumerate(days):
        cx, cy = (m % 6) * 174, (m // 6) * 160
        for d in range(n):
            x, y = cx + (d % 7) * 21, cy + (d // 7) * 27
            r = f'<rect x="{x}" y="{y}" width="17" height="22" rx="2"/>'
            (hit if d == [3,16,9,24,12,5,20,8,27,14,2,18][m] else blank).append(r)
    return ('<svg class="year" viewBox="0 0 1017 292" role="img" aria-label="A calendar of 365 days with 12 of them filled in">'
            f'<g fill="#ffffff2e">{"".join(blank)}</g><g fill="#fffdf9">{"".join(hit)}</g></svg>')

def floor():
    import random
    r = random.Random(11); out = []; i = 0
    for row in range(9):
        x = -r.randint(0, 24)
        while x < 100:
            w = r.randint(34, 58)
            out.append(f'<i style="--i:{i};left:{x}%;width:{w}%;top:calc({row}*100%/9);background-position:{-r.randint(0,900)}px {-(r.randint(0,5)*166+4)}px"></i>')
            x += w; i += 1
    return '<div class="floor" aria-hidden="true">' + ''.join(out) + '</div>'

def score_bar():
    return ('<div class="scale" role="img" aria-label="21.4 percent of stores scored under 50, 68.6 percent scored 50 to 89, 10 percent scored 90 or better">'
            '<i style="width:21.4%">21.4%<small>Poor, under 50</small></i><i style="width:68.6%">68.6%<small>Needs work, 50 to 89</small></i><i style="width:10%">10%<small>Good, 90+</small></i></div>')

def barbell():
    plates = [(300, 150, '#a8360b', 'Site'), (346, 132, '#f6bc97', 'Search'), (388, 112, '#ed773a', 'Ads'), (426, 90, '#f7f3ec', 'Follow-up')]
    g = ''
    for n, (x, h, c, t) in enumerate(plates):
        ink = '#fffdf9' if c == '#a8360b' else '#211f1b'
        for side in (1, -1):
            px = x if side == 1 else 520 - x - 34
            g += f'<g style="--n:{n};--from:{140*side}px"><rect x="{px}" y="{180-h}" width="34" height="{h*2}" rx="6" fill="{c}"/>' + (f'<text transform="translate({px+23} 180) rotate(-90)" text-anchor="middle" font-size="19" font-weight="800" fill="{ink}">{t}</text>' if h > 85 else '') + '</g>'
    return ('<svg viewBox="0 0 520 360" role="img" aria-label="A barbell loaded with four plates: site, search, ads and follow-up">'
            '<rect x="6" y="173" width="508" height="14" rx="7" fill="#cfc8ba"/><rect x="286" y="160" width="12" height="40" rx="3" fill="#8b8b7c"/><rect x="222" y="160" width="12" height="40" rx="3" fill="#8b8b7c"/>'
            f'<g class="plates">{g}</g></svg>')

def moisture():
    rows = [[12,11,12,13,12,11],[16,18,19,17,16,15],[31,38,42,40,34,28],[58,71,78,74,66,52],[82,91,96,94,88,79]]
    s = ''; n = 0
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            c = '#fffdf9' if v < 20 else '#f6bc97' if v < 45 else '#ed773a' if v < 75 else '#a8360b'; ink = '#fffdf9' if v >= 75 else '#211f1b'
            s += f'<circle style="--n:{n}" cx="{44+x*84}" cy="{44+y*84}" r="34" fill="{c}" stroke="#211f1b" stroke-opacity=".25"/><text x="{44+x*84}" y="{51+y*84}" text-anchor="middle" font-size="22" font-weight="700" fill="{ink}">{v}</text>'; n += 1
    return f'<svg class="dots" viewBox="0 0 510 460" role="img" aria-label="Sample moisture map: dry readings at the top of the wall, wet readings at the bottom">{s}<text x="4" y="455" font-size="17" fill="#211f1b">Sample wall moisture map, percent</text></svg>'

def elevation():
    p = []; n = 0
    def add(tag, **a):
        nonlocal n
        p.append(f'<{tag} pathLength="1" style="--n:{n}" ' + ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in a.items()) + '/>'); n += 1
    add('line', x1=0, y1=330, x2=520, y2=330); add('rect', x=60, y=120, width=400, height=210); add('polyline', points='40,120 260,60 480,120', fill='none')
    for x in (90, 180, 310, 400): add('rect', x=x, y=155, width=48, height=62)
    for x in (90, 180, 310, 400): add('rect', x=x, y=245, width=48, height=50)
    add('rect', x=240, y=230, width=52, height=100); add('line', x1=60, y1=360, x2=460, y2=360); add('line', x1=60, y1=350, x2=60, y2=370); add('line', x1=460, y1=350, x2=460, y2=370)
    return ('<svg class="draw" viewBox="0 0 520 400" role="img" aria-label="A builder’s elevation drawing in chalk line"><g fill="none" stroke="#a8360b" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
            + ''.join(p) + '</g><text x="260" y="392" text-anchor="middle" font-size="22" font-weight="800" fill="#7d2606">Sheet A-1: the job you want next</text></svg>')

VISUALS = {'year': year_grid, 'floor': floor, 'scores': score_bar}
SIGNS = {'fitness': barbell, 'restoration': moisture, 'construction': elevation}
