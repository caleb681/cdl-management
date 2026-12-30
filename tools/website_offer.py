"""Current public prices, approved by Caleb Foglesong on December 30, 2026.

Every price on the flooring pages comes from here. Change a number once and rebuild.
"""

PLATFORM_MONTHLY = 1750
SITE_MONTHLY = 199
SITE_START = 500
PROMO_END = 'March 31, 2027'
ADDED_PLATFORM = 300
ADS_INCLUDED = 1500
AD_STEPS = [(1500, 0), (3000, 250), (5000, 500), (7500, 750), (10000, 1000)]

PLATFORM_PRICE = f'${PLATFORM_MONTHLY:,} a month per showroom'
SITE_PRICE = f'${SITE_MONTHLY} a month, plus ${SITE_START} to start'
PLATFORM_PRICE_HTML = f'${PLATFORM_MONTHLY:,}<small> / month per showroom</small>'
PLATFORM_SUMMARY = ('Google search work, your Google Business Profile, website pages, business listings, AI search, '
                    f'ads on one platform with up to ${ADS_INCLUDED:,} a month in ad spend, a CRM and a plain monthly report.')
PLATFORM_TERMS = ('Month to month, with no long-term contract. There is a one-time start-up fee, and it is in your written quote. '
                  'You pay Google or Facebook directly for the ads.')
SITE_SUMMARY = ('A ready-made design with your name, colors, words and photos. About five pages for one showroom, with hosting.')
SITE_TERMS = (f'Sign up by {PROMO_END}, and your price is locked for 12 months from the day you sign up. No contract. '
              'The monthly price starts when your website is live.')
PRICE_DESCRIPTION = (f'Flooring marketing prices: the Growth Platform is ${PLATFORM_MONTHLY:,} a month per showroom. '
                     f'Website promotion: ${SITE_MONTHLY} a month plus ${SITE_START} to start. No contract.')

PLAN_FAQ = (
    'How much does flooring marketing cost?',
    f'Our Growth Platform is {PLATFORM_PRICE}. That covers {PLATFORM_SUMMARY} {PLATFORM_TERMS} '
    f'If you only need a website, we have a promotion at {SITE_PRICE}. <a href="/pricing/">See what each one includes.</a>'
)

PLAN_FAQS = [
    ('Is there a contract?',
     'No. It’s month to month. If we don’t do what we say, you can let us go. How it works if you want to stop is written in your quote.'),
    ('What is the start-up fee on the Growth Platform?',
     'It’s a one-time fee to get everything set up. The exact number is in your written quote, so you see it all before you decide.'),
    ('Who pays for the ads?',
     f'You pay Google or Facebook directly. We run the ads. The Growth Platform covers one platform, with up to ${ADS_INCLUDED:,} a month in ad spend.'),
    ('Do I need a new website?',
     'No. The Growth Platform can run on the site you have, as long as we can get into it and it works.'),
    ('When does the website promotion end?',
     f'Sign up by {PROMO_END}. Your price is locked for 12 months from the day you sign up. You’re not locked in to anything.'),
    ('Can I hire you for one service?',
     'Yes. Tell us which one, and we’ll quote it in writing.'),
    ('What if I have more than one showroom?',
     'The Growth Platform is priced per showroom. We’ll put together an exact number for all of them.'),
    ('What stays mine?',
     'Your domain, your Google accounts, your words and your photos.'),
]


def ad_table():
    rows = ''.join(f'<tr><td>Up to ${top:,}</td><td>{"Included" if not extra else f"${extra:,}"}</td></tr>' for top, extra in AD_STEPS)
    return ('<div class="tbl fit"><table><tr><th>If you spend this much on ads each month</th>'
            f'<th>Added to the ${PLATFORM_MONTHLY:,}</th></tr>{rows}'
            f'<tr><td>Over ${AD_STEPS[-1][0]:,}</td><td>We’ll quote it</td></tr></table></div>')


def pricing_content():
    return f'''<nav class="toc" aria-label="On this page"><b>On this page</b><a href="#included">Growth Platform</a><a href="#separate">Ad prices</a><a href="#website">Website promotion</a><a href="#terms">Questions</a></nav>
<section id="included"><div class="callout"><span class="eyebrow">We do the marketing for you</span><h2>Growth Platform</h2>
<p class="answer"><strong>{PLATFORM_PRICE}</strong></p><p>{PLATFORM_TERMS}</p><p><a class="btn" href="/contact/">Talk with us <span aria-hidden="true">→</span></a></p></div>
<h3>What you get</h3><ul>
<li><strong>Google search.</strong> We fix what keeps your website from showing up, and make it load faster.</li>
<li><strong>Google Business Profile.</strong> We keep it right and keep it active.</li>
<li><strong>Website pages.</strong> We write new ones and fix the weak ones.</li>
<li><strong>Listings.</strong> Your name, address and phone match everywhere.</li>
<li><strong>AI search.</strong> We work on whether ChatGPT and Google mention you, and look at it every month.</li>
<li><strong>Ads.</strong> We run one platform, Google or Facebook, with up to ${ADS_INCLUDED:,} a month in ad spend.</li>
<li><strong>CRM.</strong> Leads, quotes and follow-up in one place.</li>
<li><strong>A plain monthly report.</strong> What we did and what changed.</li>
<li><strong>A second look.</strong> We check a few days after we change something, not a year later.</li></ul>
<h3>What costs extra</h3><ul>
<li>The one-time start-up fee, in your written quote.</li>
<li>The money for ads, paid straight to Google or Facebook.</li>
<li>Each added ad platform: ${ADDED_PLATFORM} a month.</li>
<li>Ad spend over ${ADS_INCLUDED:,} a month, at the set prices below.</li>
<li>A new website, photos, visualizers and bigger projects.</li></ul></section>
<section id="separate"><h2>If you spend more on ads</h2><p>Set prices, so there’s nothing to figure out each month. Go by your total ad spend across every platform. Each added platform is ${ADDED_PLATFORM} more a month.</p>{ad_table()}</section>
<section id="website"><div class="callout"><span class="eyebrow">Promotion, through {PROMO_END}</span><h2>Just need a website?</h2>
<p class="answer"><strong>{SITE_PRICE}</strong></p><p>{SITE_SUMMARY}</p><p>{SITE_TERMS}</p><p><a class="btn" href="/contact/">Ask about a website <span aria-hidden="true">→</span></a></p></div>
<p>It doesn’t include Google work, ads or the CRM. You can add those later. A custom design, product catalogs, room visualizers, online checkout and photography are quoted separately.</p></section>'''
