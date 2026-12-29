"""Builds plus.json: summary, costs, checklist, price check, traffic, year-round notes and hazards for every live house.

  python3 wa/tools/enrich.py     reads listings.json (never changes it) and rewrites plus.json

Inputs: tools/notes.txt (one hand-written line per house) and tools/data/hazard.json (made with tools/official_check.js).
A live house without a line in either file is reported: write it, then run this again.
Money is in Australian dollars. All of it is an estimate.
"""
import json, os, re, statistics, sys
from money import EXTRA, dollars, duty
HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, '..', 'listings.json')
OUT = os.path.join(HERE, '..', 'plus.json')
HAZ = os.path.join(HERE, 'data', 'hazard.json')
KEYS = ['land', 'appr', 'pool', 'zone', 'struct', 'termite', 'util', 'alarms', 'tenant', 'ins', 'buyer']
MEDIAN = {'Bunbury': 660000, 'Geraldton': 550000, 'Broome': 765000}   # REIWA median house price, year to September 2025
CLIMATE = {
 'Geraldton': ('Sunny almost all year and warm, with mild winters. The strong afternoon south wind from about October to March is what residents complain about most.',
               'Winter fronts bring wind and rain. Tropical cyclones rarely come this far south, but it has happened.'),
 'Perth north coast': ('Hot, dry summers and mild, wet winters. The sea breeze cools most summer afternoons and is strong right by the coast.',
                       'Winter storms bring strong wind and heavy rain. Summer has a few days at 40°C or more.'),
 'Broome': ('Tropical: warm all year. May to October is dry and pleasant. December to April is very humid, 30 to 40°C, with heavy rain.',
            'Cyclone area from about November to April: check the cyclone rating of the house and shutters, and expect much dearer insurance.')}
CLIMATE['Rockingham'] = CLIMATE['Mandurah'] = ('Hot, dry summers and mild, wet winters. The sea breeze cools most summer afternoons.', CLIMATE['Perth north coast'][1])
CLIMATE['Bunbury'] = ('Warm, dry summers a little cooler than Perth, and the wettest winters of the areas on this map. You will want heating.', 'Winter storms bring strong wind and heavy rain.')


CLIMATE['Busselton'] = ('Warm, dry summers with cool nights, and mild, wet winters. The bay is sheltered. The ocean side of the cape gets the wind.', 'Winter storms bring strong wind and heavy rain, and can push the sea into the low streets near the bay.')


def r(x, step): return int(round(x / step) * step)


def notes():
    out = {}
    for line in open(os.path.join(HERE, 'notes.txt'), encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        p = line.rstrip('\n').split('|')
        ck = {}
        for part in filter(None, re.split(r';(?=[a-z]+=)', p[6])):
            k, v = part.split('=', 1); s, _, n = v.partition(':'); ck[k] = [s, n]
            assert k in KEYS and s in ('C', 'P', 'A'), (p[0], part)
        out[p[0]] = dict(why=p[1], trade=p[2], notfor=p[3], traffic=p[4], car=p[5], checks=ck, market=p[7] if len(p) > 7 else '')
    return out


def num(pat, d):
    m = re.search(pat, d['fields'].get('Building', ''))
    return int(m.group(1).replace(',', '')) if m else None


def build_year(d): return num(r'built (\d{4})', d)
def floor_area(d): return num(r'([\d,]+) m² floor area', d)


def struct(y):
    if not y: return ['A', 'Build year not given']
    if y < 1990: return ['A', f'Built {y}: ask about asbestos, old wiring, the roof and the pool equipment']
    if y < 2010: return ['A', f'Built {y}: have the roof, wet areas and pool equipment inspected']
    return ['A', f'Built {y}: fairly new, but still have a building inspection']


def zone(h):
    if not h: return ['A', 'Hazard maps not looked up yet']
    bad = [t for k, t in (('bush', 'bushfire-prone area'), ('flood', 'floodplain')) if h[k]]
    if bad: return ['P', 'Inside the mapped ' + ' and '.join(bad)]
    return ['C', "Not in the state's mapped bushfire-prone or floodplain areas"]


def costs(d, h):
    p, y = d['price_aud'], build_year(d)
    solar = 'solar' in json.dumps(d['fields']).lower()
    fix = [5000, 25000] if not y else [10000, 40000] if y < 1990 else [5000, 20000] if y < 2006 else [2000, 10000]
    v = p or 900000
    ins = [5000, 12000] if d['region'] == 'Broome' else [2200, 5000] if h and (h['bush'] or h['flood']) else [1700, 3500]
    c, w = d.get('council_aud'), d.get('water_aud')
    rows = [['Council rates' + (' (from the advert)' if c else ''), c or 2000, c or 3900],
            ['Water and sewer' + (' (from the advert)' if w else ''), w or 1000, w or 1850],
            ['Home insurance', *ins], ['Pool: chemicals, service, power', 1000, 4200],
            ['Electricity and gas' + (', with solar' if solar else ''), *([1000, 3000] if solar else [2000, 4500])],
            ['Repairs and upkeep', v * .004, v * .01]]
    rows = [[a, r(b, 50), r(e, 50)] for a, b, e in rows]
    buy = [duty(p) + 3000, duty(p) + 7500] if p else None
    return dict(buy=[r(x, 100) for x in buy] if buy else None, fix=fix,
                total=[r(p + buy[0] + fix[0], 1000), r(p + buy[1] + fix[1], 1000)] if p else None,
                year=[sum(x[1] for x in rows), sum(x[2] for x in rows)], rows=rows)


def climate(d, h):
    w, storm = CLIMATE[d['region']]; m = h and h['tide_m']
    salt = 'not looked up yet' if m is None else 'high: metal, paint and air conditioners wear faster this close to the water' if m < 1000 else \
           'moderate: the sea wind still carries salt' if m < 2500 else 'lower at this distance from the water'
    return dict(weather=w, storm=storm, salt=salt)


def main():
    j = json.load(open(LIST, encoding='utf-8')); N = notes()
    haz = json.load(open(HAZ, encoding='utf-8'))
    live = [d for d in j['listings'] if d.get('status_code') == 'live' and not d.get('deleted')]
    ppm = {d['id']: d['price_aud'] / floor_area(d) for d in live if floor_area(d) and d['price_aud']}
    grp = {x: [ppm[d['id']] for d in live if d['region'] == x and d['id'] in ppm] for x in {d['region'] for d in live}}
    prev = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    out, missing = {}, [d['id'] for d in live if d['id'] not in N]
    for d in live:
        i, h = d['id'], haz.get(d['id'])
        if i in missing: continue
        n = N[i]; ck = {k: n['checks'].get(k) or ['A', ''] for k in KEYS}
        for k, v in (('struct', struct(build_year(d))), ('zone', zone(h)),
                     ('pool', ['A', 'Ask for the current barrier certificate: councils inspect at least every 4 years']),
                     ('alarms', ['A', 'The seller must have mains smoke alarms no older than 10 years before the sale']),
                     ('buyer', ['A', 'Until 30 June 2029 foreign persons, including temporary residents, may not buy an established home, with few exceptions. Citizens and permanent residents can'])):
            if k not in n['checks']: ck[k] = v
        hist = (prev.get(i) or {}).get('history') or [[d['found'], d['price_aud']]]
        if hist[-1][1] != d['price_aud']: hist.append([j['updated'], d['price_aud']])
        g, med = grp[d['region']], MEDIAN.get(d['region'])
        mk = n['market'] + (f" The median house in {d['region']} sold for A${med:,} in the year to September 2025." if med else '')
        D = dollars
        out[i] = dict(why=D(n['why']), trade=D(n['trade']), notfor=D(n['notfor']), traffic=n['traffic'], car=n['car'], checks={k: [v[0], D(v[1])] for k, v in ck.items()},
                      cost=costs(d, h), climate=climate(d, h), history=hist, market=D(mk.strip()),
                      ppm=dict(own=round(ppm[i]), median=round(statistics.median(g)), n=len(g)) if i in ppm and len(g) > 2 else None,
                      hazard={k: v for k, v in h.items() if k != 'at'} if h else None)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if missing: print('WRITE A LINE IN tools/notes.txt FOR:', ' '.join(missing))
    nh = [d['id'] for d in live if d['id'] not in haz]
    if nh: print('NO HAZARD DATA FOR:', ' '.join(nh), '(see tools/official_check.js)')
    print(len(out), 'houses in plus.json')
    return bool(missing)


if __name__ == '__main__': sys.exit(main())
