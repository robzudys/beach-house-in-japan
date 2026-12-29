#!/usr/bin/env python3
"""Builds the area guide pages (areas/*.html) and areas/areas.json from areas/data/*.json.

WA copy of tools/areas_build.py. Run from the repository root after changing a guide or adding one:
  python3 wa/tools/areas_build.py
It writes only inside wa/areas/.
It also lists houses on the map that have no guide yet. A new house gets the guide of the nearest
known house (up to 20 km) by itself, so the daily update does not have to run this script.
"""
import html, json, math, pathlib
import crime
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / 'areas/data', ROOT / 'areas'
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LONG = 'January February March April May June July August September October November December'.split()
E = lambda s: html.escape(str(s), quote=True)
load = lambda p: json.loads(p.read_text(encoding='utf-8'))

ORDER = load(DATA / '_order.json')
AREAS = [load(DATA / f'{s}.json') for s in ORDER]
HOUSES = {h['id']: h for h in load(ROOT / 'listings.json')['listings']}
OUTLINE = (DATA / '_wa-outline.txt').read_text()
KINDS = {'official': 'official', 'reference': 'reference', 'resident': "resident's account", 'news': 'news', 'travel': 'travel guide'}
SECTIONS = [('houses-here', 'Houses here'), ('good-hard', 'Good and hard'), ('weather', 'Weather'), ('sea', 'Surf, dive and swim'),
            ('nature', 'Nature'), ('culture', 'Culture and history'), ('customs', 'Local customs'), ('festivals', 'Festivals'), ('food', 'Food'),
            ('transport', 'Getting there and around'), ('daily', 'Daily life'), ('crime', 'Crime'), ('residents', 'What residents say'), ('see', 'Worth a visit'), ('sources', 'Sources')]

for a in AREAS:
    if a['tagline'].count('.') == 1:
        a['tagline'] = a['tagline'].rstrip('.')
    a['points'] = [[HOUSES[h]['lat'], HOUSES[h]['lng']] for h in a['houses'] if h in HOUSES]
    if not a['points']:
        raise SystemExit(f"{a['slug']}: none of its houses is in listings.json")
    a['lat'] = sum(p[0] for p in a['points']) / len(a['points'])
    a['lng'] = sum(p[1] for p in a['points']) / len(a['points'])


def area_of(h):
    """Same rule as areas/lookup.js."""
    for a in AREAS:
        if h['id'] in a['houses']:
            return a
    best, km = None, 20
    for a in AREAS:
        for lat, lng in a['points']:
            d = math.hypot(lat - h['lat'], (lng - h['lng']) * math.cos(math.radians(h['lat']))) * 111.2
            if d < km:
                best, km = a, d
    return best


def xy(a):  # same projection as _wa-outline.txt
    return (a['lng'] - 112.5) * math.cos(math.radians(25)) * 24, (-13.3 - a['lat']) * 24


def page(title, desc, body, current):
    nav = ''.join(f'<a href="{u}"{" aria-current=page" if k == current else ""}>{t}</a>'
                  for k, u, t in [('map', '../', 'House map'), ('areas', './', 'Area guides'), ('basics', 'basics.html', 'WA basics')])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="areas.css">
</head>
<body>
<nav class="site" aria-label="Site"><b>WA coast family houses</b>{nav}</nav>
<main>
{body}
</main>
<script src="lookup.js"></script>
<script src="areas.js"></script>
</body>
</html>
'''


paras = lambda v: ''.join(f'<p>{E(p)}</p>' for p in v)
bullets = lambda v: '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in v) + '</ul>'
num = lambda v: f'{v:g}'


def chart_temp(c):
    x, w = lambda i: 34 + i * 32.5, 16
    y = lambda t: 14 + (35 - t) * 3.8     # -5 to 35 degrees, the same scale on every page
    g = ''.join(f'<line x1="28" x2="420" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#d5e6ec"/><text x="24" y="{y(t)+4:.1f}" text-anchor="end">{t}°</text>' for t in (0, 10, 20, 30))
    hi, lo = max(c['high']), min(c['low'])
    b = ''
    for i, (h, l) in enumerate(zip(c['high'], c['low'])):
        b += (f'<g data-t="{LONG[i]}: high {num(h)}°C, low {num(l)}°C" tabindex="0" role="img" aria-label="{LONG[i]}: high {num(h)}, low {num(l)} degrees">'
              f'<rect x="{x(i)-8:.1f}" y="10" width="32" height="162" fill="transparent"/><rect class="m" x="{x(i):.1f}" y="{y(h):.1f}" width="{w}" height="{y(l)-y(h):.1f}" rx="4" fill="var(--temp)"/>'
              f'<text x="{x(i)+w/2:.1f}" y="188" text-anchor="middle">{MONTHS[i][0]}</text></g>')
    ih, il = c['high'].index(hi), c['low'].index(lo)
    b += f'<text class="v" x="{x(ih)+8:.1f}" y="{y(hi)-4:.1f}" text-anchor="middle">{num(hi)}°</text><text class="v" x="{x(il)+8:.1f}" y="{y(lo)+13:.1f}" text-anchor="middle">{num(lo)}°</text>'
    return f'<figure class="chart"><figcaption>Normal day high and night low, °C</figcaption><svg viewBox="0 0 426 194">{g}{b}</svg><p class="tip muted">Each bar runs from the night low to the day high. Tap or point at a month.</p></figure>'


def chart_rain(c):
    x, w = lambda i: 38 + i * 32, 18
    y = lambda r: 166 - r * 150 / 650      # 0 to 650 mm, the same scale on every page
    g = ''.join(f'<line x1="32" x2="420" y1="{y(r):.1f}" y2="{y(r):.1f}" stroke="#d5e6ec"/><text x="28" y="{y(r)+4:.1f}" text-anchor="end">{r}</text>' for r in (0, 200, 400, 600))
    b, m = '', max(c['rain'])
    for i, r in enumerate(c['rain']):
        t, h = y(r), 166 - y(r)
        k = min(4, h)
        b += (f'<g data-t="{LONG[i]}: {num(r)} mm of rain" tabindex="0" role="img" aria-label="{LONG[i]}: {num(r)} millimetres">'
              f'<rect x="{x(i)-7:.1f}" y="10" width="32" height="158" fill="transparent"/>'
              f'<path class="m" d="M{x(i):.1f} 166V{t+k:.1f}q0 -{k:g} {k:g} -{k:g}h{w-2*k:g}q{k:g} 0 {k:g} {k:g}V166z" fill="var(--rain)"/>'
              f'<text x="{x(i)+w/2:.1f}" y="188" text-anchor="middle">{MONTHS[i][0]}</text></g>')
    i = c['rain'].index(m)
    b += f'<text class="v" x="{x(i)+9:.1f}" y="{y(m)-5:.1f}" text-anchor="middle">{num(m)}</text>'
    return f'<figure class="chart"><figcaption>Normal rain, mm a month</figcaption><svg viewBox="0 0 426 194">{g}{b}</svg><p class="tip muted">{sum(c["rain"]):,.0f} mm in a normal year. Tap or point at a month.</p></figure>'


def climate_table(c):
    rows = [('High °C', c['high']), ('Low °C', c['low']), ('Rain mm', c['rain'])] + ([('Sun hours', c['sun'])] if c.get('sun') else [])
    return ('<details><summary>Show the numbers</summary><div class="tw"><table><tr><th scope="col">Month</th>' + ''.join(f'<th scope="col">{m}</th>' for m in MONTHS) + '</tr>'
            + ''.join(f'<tr><th scope="row">{n}</th>' + ''.join(f'<td>{num(v)}</td>' for v in r) + '</tr>' for n, r in rows) + '</table></div></details>'
            f'<p class="small muted">Averages, {E(c["period"])}, Bureau of Meteorology, station {E(c["station"])}, about {c["km"]} km from the houses.</p>')


def locator(a):
    x, y = xy(a)
    return f'<svg viewBox="0 0 370 534" role="img" aria-label="Place on the map of Western Australia"><path class="jp" d="{OUTLINE}"/><circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="9"/></svg>'


UNCONFIRMED = ('<h3>Not confirmed: check before you buy</h3><p>Unless this page says otherwise, we have not confirmed the council rates and any extra levy or estate rules for the exact address, '
               'what insurance will cost, or on which dates the lifeguards work this season. Ask the agent, the council, an insurer and Surf Life Saving WA.</p>')


def crime_section(a):
    """Police figures for the suburbs that have houses in this area. Information only."""
    names = sorted({crime.suburb(h) for h in HOUSES.values() if area_of(h) is a} & set(crime.C['suburbs']))
    rows = [(n, crime.C['suburbs'][n]) for n in names]
    cells = lambda s: [f"{s['totals'][-1]:,}", f"{s['totals'][-2]:,}", f"{crime.rate(s['totals'][-1], s['residents']):.0f}", s['burglary'], f"{crime.rate(s['burglary'], s['residents']):.1f}", s['car_theft'], s['theft'], s['damage'], s['assault'], s['robbery']]
    head = ['Suburb', 'All offences', 'Year before', 'Per 1,000 residents', 'Burglary', 'Burglary per 1,000', 'Stolen vehicles', 'Other theft', 'Property damage', 'Assault, not family', 'Robbery']
    extra = [f"{n}: {crime.NOTES[s['note']].strip()}" for n, s in rows if s.get('note')]
    return (f'<p>Offences recorded by police in the suburbs where the houses are, {E(crime.C["period"])}. The whole state has about {crime.STATE} offences and {crime.STATE_B} burglaries for every 1,000 residents.</p>'
            '<div class="tw"><table><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in head) + '</tr>'
            + ''.join(f'<tr><th scope="row">{E(n)}</th>' + ''.join(f'<td>{c}</td>' for c in cells(s)) + '</tr>' for n, s in rows) + '</table></div>'
            + paras(extra) + f'<p class="small muted">Source: <a href="{E(crime.C["source"])}" target="_blank" rel="noopener">WA Police crime statistics</a>, read on 29 December 2026. Residents are from the 2021 census, so the rates are approximate. '
            'All offences also include drug, fraud and family offences. An offence counts where it happened, not where the people live. Small suburbs jump from year to year.</p>')


def guide(i, a):
    p = a.get('photo')
    hero = (f'<figure class="hero"><img src="{E(p["thumb"])}" alt="{E(p["alt"])}"><figcaption>{E(p["alt"])}. Photo: {E(p["author"])}, {E(p["license"])}, '
            f'<a href="{E(p["page"])}" target="_blank" rel="noopener">Wikimedia Commons</a>.</figcaption></figure>') if p else ''
    items = lambda v, when=False: '<ul class="items">' + ''.join(
        f'<li><span><b>{E(x["name"])}</b>' + (f'<span class="when">{E(x["when"])}</span>' if when else '') + f'</span><span>{E(x["what"])}</span></li>' for x in v) + '</ul>'
    sec = {
        'houses-here': '<div class="houses" id="houses" data-area="%s"><p>Loading the houses…</p></div>' % a['slug'],
        'good-hard': f'<div class="two"><div><h3>Good</h3>{bullets(a["good"])}</div><div><h3>Hard</h3>{bullets(a["hard"])}</div></div>',
        'weather': paras(a['weather']) + f'<div class="charts">{chart_temp(a["climate"])}{chart_rain(a["climate"])}</div>' + climate_table(a['climate']),
        'festivals': items(a['festivals'], True),
        'food': paras(a['food']) + items(a['dishes']),
        'daily': paras(a['daily']) + UNCONFIRMED,
        'crime': crime_section(a),
        'see': items(a['see']),
        'sources': '<ol class="src">' + ''.join(f'<li><a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["title"])}</a> <span class="muted">({KINDS.get(s["kind"], E(s["kind"]))})</span></li>' for s in a['sources'])
                   + '</ol><p class="small muted">Written on 29 December 2026 from these pages. Nobody visited the area for this guide. A few everyday points, such as snakes, salt and parking, are general knowledge. Dates, fares and timetables change, so check them before you travel.</p>',
    }
    titles = dict(SECTIONS)
    body = ''.join(f'<section id="{k}"><h2>{t}{" (<span id=hcount>…</span>)" if k == "houses-here" else ""}</h2>{sec.get(k) or paras(a[k])}</section>' for k, t in SECTIONS)
    prev, nxt = AREAS[i - 1] if i else None, AREAS[i + 1] if i + 1 < len(AREAS) else None
    pn = '<nav class="pn" aria-label="Other guides">' + (f'<a href="{prev["slug"]}.html">← {E(prev["name"])}</a>' if prev else '<span></span>') + (f'<a href="{nxt["slug"]}.html">{E(nxt["name"])} →</a>' if nxt else '') + '</nav>'
    return page(a['name'] + ': area guide', a['tagline'], f'''<header class="top"><p class="crumb"><a href="./">Area guides</a> / {E(a["group"])}</p>
<h1>{E(a["name"])}</h1><p class="ja">{E(a["local"])}</p><p class="lead">{E(a["tagline"])}</p></header>
{hero}
<div class="cols"><nav class="toc" aria-label="On this page"><strong>On this page</strong><a href="#about">About the area</a>{''.join(f'<a href="#{k}">{t}</a>' for k, t in SECTIONS)}{locator(a)}</nav>
<div class="body"><section id="about"><dl class="facts">{''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in a["facts"])}</dl>{paras(a["intro"])}
<p class="small muted">New to Western Australia? Read <a href="basics.html">WA basics</a> first: manners, sea safety, driving, money, buying rules and emergencies that are the same everywhere.</p></section>
{body}{pn}</div></div>''', 'areas')


def index():
    dots = ''.join(f'<a href="{a["slug"]}.html" aria-label="{E(a["name"])}"><title>{E(a["name"])}</title><circle cx="{xy(a)[0]:.1f}" cy="{xy(a)[1]:.1f}" r="7" fill="transparent"/><circle class="dot" cx="{xy(a)[0]:.1f}" cy="{xy(a)[1]:.1f}" r="3.6"/></a>' for a in AREAS)
    # most of the guides sit close together, so this stretch gets its own larger map
    near, last = '', 0
    for a in AREAS:
        (x, y), name = xy(a), a['name'].split(':')[0]
        if y > 430:
            ty = last = max(y + .4, last + 2.7) if last else y + .8     # labels never overlap
            near += f'<a href="{a["slug"]}.html"><circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r=".9"/><text x="76" y="{ty:.1f}">{E(name)}</text></a>'
    out = ''
    for g in dict.fromkeys(a['group'] for a in AREAS):
        out += f'<section class="group"><h2>{E(g)}</h2><div class="grid">'
        for a in (x for x in AREAS if x['group'] == g):
            c, p = a['climate'], a.get('photo')
            text = ' '.join([a['name'], a['local'], a['region'], a['group'], a['tagline']] + [HOUSES[h]['title'] for h in a['houses'] if h in HOUSES]).lower()
            small = p['thumb'].replace('/1280px-', '/500px-') if p else ''
            out += (f'<a class="area" href="{a["slug"]}.html" data-text="{E(text)}" data-winter="{c["high"][6]}" data-rain="{sum(c["rain"]):.0f}" data-n="{len(a["houses"])}">'
                    + (f'<img src="{E(small)}" alt="" loading="lazy">' if p else '')
                    + f'<div><h3>{E(a["name"])}</h3><p>{E(a["tagline"])}</p><p class="w"><span data-count="{a["slug"]}">{len(a["houses"])} houses</span> · {E(a["region"])}<br>Day high {c["high"][1]:.0f}°C in February, {c["high"][6]:.0f}°C in July<br>{sum(c["rain"]):,.0f} mm of rain a year</p></div></a>')
        out += '</div></section>'
    return page('Area guides: WA coast family houses', 'A guide to every area of the WA coast where the houses on the map are.', f'''<header class="idx"><div><h1>Area guides</h1>
<p class="lead">{len(AREAS)} guides cover the places where the <span id="total">{sum(len(a["houses"]) for a in AREAS)}</span> houses on the map are: weather, nature, culture, customs, food, transport, daily life and what residents say.</p>
<p>Start with <a href="basics.html">WA basics</a> if the state is new to you.</p></div>
<svg viewBox="0 0 370 534" role="group" aria-label="Map of Western Australia with a link to each guide"><path class="jp" d="{OUTLINE}"/>{dots}</svg>
<svg class="near" viewBox="58 430 56 64" role="group" aria-label="Perth to Dunsborough, enlarged, with a link to each guide"><path class="jp" d="{OUTLINE}"/>{near}</svg></header>
<div class="tools"><label>Find a place<input id="q" type="search" placeholder="Town, suburb or region"></label>
<label>Order<select id="sort"><option value="place">North to south</option><option value="winter">Warmest winter first</option><option value="rain">Least rain first</option><option value="n">Most houses first</option></select></label></div>
<p id="unplaced" class="small" hidden></p><p id="none" hidden>No guide matches that word.</p>
<div id="list"><div id="flat" class="grid"></div>{out}</div>
<p class="small muted">Coastline: Natural Earth. Weather: Bureau of Meteorology averages. Photo credits are on each guide.</p>''', 'areas')


for i, a in enumerate(AREAS):
    (OUT / f'{a["slug"]}.html').write_text(guide(i, a), encoding='utf-8')
(OUT / 'index.html').write_text(index(), encoding='utf-8')
(OUT / 'basics.html').write_text(page('WA basics: WA coast family houses', 'Manners, sea safety, driving, money, school, pools and emergencies: what is the same all over the coast of Western Australia.', (DATA / '_basics.html').read_text(encoding='utf-8'), 'basics'), encoding='utf-8')
(OUT / 'areas.json').write_text(json.dumps([{'slug': a['slug'], 'name': a['name'], 'houses': a['houses'], 'points': [[round(x, 4) for x in p] for p in a['points']]} for a in AREAS], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
none = [h for h in HOUSES.values() if not h.get('deleted') and h.get('status_code') != 'gone' and not area_of(h)]
print(f'{len(AREAS)} guides built.', 'Houses without a guide: ' + ', '.join(h['id'] + ' ' + h['title'] for h in none) if none else 'Every live house has a guide.')
