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
    return ('<figure class="yearbox"><figcaption>What another agency’s 12-month contract bought</figcaption>'
            f'<svg class="year" viewBox="0 0 1017 292" role="img" aria-label="A calendar of 365 days. Only 12 are filled in, one small edit a month.">{"".join(out)}</svg>'
            '<p><b>365</b> days. <b>12</b> edits.</p></figure>')

def floor():
    """A short film of a floor going in. It plays once, when it is on the screen. The page starts with the finished
    floor, so nothing is missing without scripts, with reduced motion or if the film can't load."""
    return ('<figure class="film"><img data-film="/assets/scene/floor-install.webp" data-start="/assets/scene/floor-start.webp" src="/assets/scene/floor-done.webp" width="800" height="600" '
            'alt="Illustration of a wood floor being installed, row by row, from bare subfloor to a finished room"></figure>')

def score_bar():
    return ('<div class="scale" role="img" aria-label="21.4 percent of stores scored under 50, 68.6 percent scored 50 to 89, 10 percent scored 90 or better">'
            '<i style="width:21.4%">21.4%<small>Poor, under 50</small></i><i style="width:68.6%">68.6%<small>Needs work, 50 to 89</small></i><i style="width:10%">10%<small>Good, 90+</small></i></div>')

VISUALS = {'year': year_grid, 'floor': floor, 'scores': score_bar}
