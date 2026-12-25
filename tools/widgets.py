"""Calculators and drawn pictures used by the page builder. Pure HTML and SVG; tools.js adds the math."""

def field(name, label, value, hint='', prefix=''):
    small = f'<small>{hint}</small>' if hint else ''
    return f'<label>{label}{small}<input name="{name}" inputmode="decimal" value="{value}" autocomplete="off"></label>'

def calc(kind, fields, outs, note=''):
    o = ''.join(f'<div><b data-out="{k}">...</b><span>{t}</span></div>' for k, t in outs)
    n = f'<p>{note}</p>' if note else ''
    return f'<div class="tool" data-calc="{kind}"><form>{"".join(fields)}</form><div class="out" aria-live="polite">{o}{n}</div></div>'

SHORTLIST = [
    ('The first screen says what you build and which towns.', 'say what you build and where at the top of the home page.'),
    ('I can tap the phone number and it calls you.', 'make the phone number a link, at the top of every page.'),
    ('There is a page for the job you want most.', 'write one page for the job you want most.'),
    ('There is a price range somewhere.', 'add a price range. Our free price page tool writes it for you.'),
    ('It says how long a job takes.', 'say how long your most common job takes, start to finish.'),
    ('Finished jobs have their own pages, with words.', 'write up your best finished job: the problem, the fix, the time.'),
    ('There are before photos, not just after.', 'add a before photo beside your best after.'),
    ('I can see who will be in my house.', 'put real photos and names of the owner and crew on the site.'),
    ('It opens fast on a phone.', 'test the home page at pagespeed.web.dev and shrink the photos first.'),
    ('It says what happens after I call.', 'list the steps from first call to final walk-through.'),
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
    if name == 'remodel-lead':
        return calc('lead-cost', [
            field('ticket', 'The job you want', 25000, 'In dollars. A major bath, Houzz 2026.'),
            field('margin', 'Gross margin %', 29.9, 'Remodeler average, NAHB, fiscal 2024.'),
            field('share', 'Share of margin for marketing %', 15, 'What you are willing to spend to win it.'),
            field('close', 'Leads that turn into signed jobs %', 10, 'Example number. Use your own count.')],
            [('lead', 'the most one lead is worth to you'), ('job', 'the most you can spend to win one job')],
            'Change the job to $55,000 and watch the first number. Nothing you type leaves this page.')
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
    if name == 'price-page':
        def t(n, l, p, area=False):
            return f'<label>{l}<textarea name="{n}" placeholder="{p}" rows="3"></textarea></label>' if area else f'<label>{l}<input name="{n}" placeholder="{p}" autocomplete="off"></label>'
        return ('<div class="tool" data-capability><form class="noprint">'
                + t('title', 'The question people ask', 'What does a kitchen remodel cost in Sample City?') + t('range', 'Your low and high', '$45,000 to $70,000, or $210 to $290 a square foot')
                + t('based', 'The job it is based on', 'A 12 by 14 kitchen with the walls staying where they are') + t('time', 'How long it takes', 'About 10 weeks to design and order, 8 weeks in the house')
                + t('incl', 'What is included (one per line)', 'Tear-out and haul-away&#10;Cabinets, counters and floor&#10;Plumbing and electrical&#10;Permits', True)
                + t('excl', 'What is not (one per line)', 'Appliances&#10;Moving a wall&#10;Fixing damage we find behind the walls', True)
                + t('up', 'What pushes the price up (one per line)', 'Moving the sink&#10;Taking out a wall&#10;Custom cabinets', True)
                + t('date', 'When you checked it, and who to call', 'Prices checked December 2026. Call Pat at 555-0100')
                + '</form><div class="sheet"><h4 data-from="title"></h4><p class="money" data-from="range"></p><p data-from="based"></p><p data-from="time"></p><div class="two"><div><h5>What is included</h5><ul data-from="incl"></ul></div><div><h5>What is not</h5><ul data-from="excl"></ul></div></div><h5>What pushes the price up</h5><ul data-from="up"></ul><p data-from="date" style="margin-top:20px"></p></div>'
                '<div class="toolbar noprint"><button type="button" class="btn" data-print>Print or save as PDF</button><button type="button" class="btn ghost" data-copy>Copy the text</button></div></div>')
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
    """Somebody else's year: 365 days, 12 of them filled. The label says whose it is, so nobody takes it for ours."""
    days = [31,28,31,30,31,30,31,31,30,31,30,31]
    out = []
    for m, n in enumerate(days):
        cx, cy = (m % 6) * 174, (m // 6) * 160
        for d in range(n):
            hit = ' class="hit"' if d == [3,16,9,24,12,5,20,8,27,14,2,18][m] else ''
            out.append(f'<rect{hit} x="{cx + (d % 7) * 21}" y="{cy + (d // 7) * 27}" width="17" height="22" rx="2"/>')
    return ('<figure class="yearbox" data-year><figcaption>What another agency’s 12-month contract bought</figcaption>'
            f'<svg class="year" viewBox="0 0 1017 292" role="img" aria-label="A calendar of 365 days. Only 12 are filled in, one small edit a month.">{"".join(out)}</svg>'
            '<p>Day <b data-day>365</b>. Edits made: <b data-edits>12</b>.</p></figure>')

def floor():
    """A floor that goes in as you read the five steps. Without scripts it is simply a finished floor."""
    import random
    r = random.Random(11); out = []; i = 0
    for row in range(9):
        x = -r.randint(0, 24)
        while x < 100:
            w = r.randint(34, 58)
            out.append(f'<i style="--i:{i};left:{x}%;width:{w}%;top:calc({row}*100%/9);background-position:{-r.randint(0,900)}px {r.randint(0,5)*20}%"></i>')
            x += w; i += 1
    under = ('<svg class="under" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice"><g stroke="#8d7a5a" stroke-width="2"><path d="M0 100H400M0 200H400M130 0V100M270 100V200M90 200V300M330 200V300"/></g>'
             '<g class="cracks" fill="none" stroke="#3d3527" stroke-width="3.5" stroke-linejoin="round"><path d="M46 46l26 14 8 20 30 6 14 18"/><path d="M236 128l18 22 30 2 12 24"/><path d="M150 236l30-10 22 16 34-6"/></g>'
             '<g class="patches" fill="#e9e6df" stroke="#c9c3b6" stroke-width="2"><path d="M34 34q40-14 82 14t14 66q-52 18-84-12t-12-68z"/><path d="M222 112q50-12 82 22t0 58q-46 14-76-16t-6-64z"/><path d="M136 214q60-16 104 4t-2 42q-60 14-98-2t-4-44z"/></g>'
             '<path class="chalk" pathLength="1" d="M-10 150H410" stroke="#a8360b" stroke-width="5" fill="none"/></svg>')
    over = ('<svg class="over" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice"><polygon class="sun" points="70,-10 210,-10 330,310 150,310" fill="#fff6dc" opacity=".34"/>'
            '<g class="level"><rect x="70" y="132" width="260" height="38" rx="5" fill="#a8360b"/><rect x="78" y="138" width="244" height="5" fill="#ed773a"/><rect x="164" y="141" width="72" height="22" rx="11" fill="#f6e7a8" stroke="#211f1b" stroke-width="2"/><path d="M188 141v22M212 141v22" stroke="#211f1b" stroke-width="2"/><ellipse class="bubble" cx="200" cy="152" rx="9" ry="7" fill="#fffdf9" stroke="#211f1b"/></g></svg>')
    return f'<div class="floor" data-floor aria-hidden="true">{under}{"".join(out)}{over}<p class="cap"><b>5 of 5</b> <span>Walk it with you</span></p></div>'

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
    """A house drawn in chalk line, with the addition going on in dashes."""
    p = []; n = 0
    def add(tag, dash=False, **a):
        nonlocal n
        p.append((f'<{tag} class="new" style="--n:{n}" ' if dash else f'<{tag} pathLength="1" style="--n:{n}" ') + ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in a.items()) + '/>'); n += 1
    add('line', x1=0, y1=320, x2=520, y2=320); add('rect', x=40, y=170, width=270, height=150); add('polyline', points='18,172 175,60 332,172')
    add('rect', x=66, y=205, width=60, height=54); add('line', x1=96, y1=205, x2=96, y2=259); add('rect', x=150, y=222, width=50, height=98); add('rect', x=226, y=205, width=60, height=54); add('line', x1=256, y1=205, x2=256, y2=259)
    add('rect', x=152, y=112, width=46, height=38); add('polyline', points='232,100 232,62 258,62 258,118')
    add('rect', dash=True, x=310, y=196, width=168, height=124); add('polyline', dash=True, points='296,196 394,130 494,196'); add('rect', dash=True, x=338, y=228, width=112, height=92); add('line', dash=True, x1=394, y1=228, x2=394, y2=320)
    add('line', x1=310, y1=350, x2=478, y2=350); add('line', x1=310, y1=341, x2=310, y2=359); add('line', x1=478, y1=341, x2=478, y2=359)
    return ('<svg class="draw" viewBox="0 0 520 400" role="img" aria-label="A house drawn in chalk line, with an addition going on the side"><g fill="none" stroke="#a8360b" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
            + ''.join(p) + '</g><text x="394" y="386" text-anchor="middle" font-size="22" font-weight="800" fill="#7d2606">Your next job</text></svg>')

VISUALS = {'year': year_grid, 'floor': floor, 'scores': score_bar}
SIGNS = {'fitness': barbell, 'restoration': moisture, 'construction': elevation}
