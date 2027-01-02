"""Builds plus.json: summary, costs, checklist, price check, traffic, when away and hazards for every live house.

  python3 tools/enrich.py            reads listings.json (never changes it) and rewrites plus.json

Inputs: tools/notes.txt (one hand-written line per house) and tools/data/hazard.json (made by tools/hazard.py).
A live house without a line in notes.txt is reported: write the line, then run this again.
Money is in yen millions for purchase figures and yen thousands for yearly figures. All of it is an estimate.
"""
import json, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, '..', 'listings.json')
OUT = os.path.join(HERE, '..', 'plus.json')
HAZ = os.path.join(HERE, 'data', 'hazard.json')

KEYS = ['land', 'rebuild', 'reg', 'zone', 'quake', 'util', 'abroad', 'ins']
NO_FEE = {'6', 'M3', 'K11', 'B4', 'X1', 'S25', 'K25', 'K35'}                    # the seller sells directly
HALF_FEE = {'S8', 'S10', 'S11', 'S32', 'S36', 'S38'}              # owner sales through the Ieichiba board
FIXED = {'B2': (36, 'common fee ¥3,000 a month'), 'S22': (24, 'parking ¥2,000 a month'),
         'S38': (60, 'parking ¥5,000 a month'), 'W1': (120, 'parking about ¥10,000 a month')}
ESTATE = {'S23', 'S24', 'S25', 'S31', 'S41', 'X1', '10'}          # estate fee exists or is likely, amount unknown
MARKET = {'1': 'On sale since September 2026.', 'S42': 'On sale since March 2024.', 'S43': 'On sale since July 2025.',
          'S32': 'On sale since 2023.', 'M11': 'On sale since December 2024.', 'B1': 'The listing is dated 11 August 2026.'}
HISTORY = {'B7': [['2026-12-21', 4.0], ['2026-12-22', 2.5]], 'S17': [['earlier', 11.3], ['2026-12-22', 10.8]],
           'S19': [['earlier', 17.0], ['2026-12-22', 13.0]]}
# the pin's height does not match, or cannot be matched with, what the listing says about the place
PIN_DOUBT = {'K4', 'K7a', 'K12b', 'K13', 'M2', 'M3', 'M9', 'S10', 'S43', 'X1'}
SNOW = {'S11', 'S42'}
CALM = {'B2', 'B7', 'B8', 'S12', 'S31', 'W5', 'W1', 'W6', 'S23', 'S29', 'S41', 'S43', 'S44'}
# houses in the mixed 'miyazaki' category that stand near the sea (the category alone does not say so)
NEAR_SEA = {'K20', 'K21', 'K23', 'K24', 'K25', 'K26', 'K29'}
CARETAKER = {'B4': 'The agency says a local cleaner can be introduced once a contract is being made.'}


def rnd(x, step=0.1): return round(round(x / step) * step, 2)


def notes():
    out = {}
    for line in open(os.path.join(HERE, 'notes.txt'), encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        p = line.rstrip('\n').split('|')
        ck = {}
        for part in filter(None, re.split(r';(?=[a-z]+=)', p[6])):
            k, v = part.split('=', 1); s, _, n = v.partition(':'); ck[k] = [s, n]
        out[p[0]] = dict(why=p[1], trade=p[2], notfor=p[3], traffic=p[4], car=p[5], checks=ck)
    return out


def build_year(d):
    m = re.search(r'\b(19[3-9]\d|20[0-2]\d)\b', d['fields'].get('Building', ''))
    return int(m.group(1)) if m else None


def concrete(d): return bool(re.match(r'\s*(RC|SRC|RCB|CB|Reinforced)', d['fields'].get('Building', '')))
def steel(d): return bool(re.match(r'\s*(Steel|Light steel)', d['fields'].get('Building', '')))


def quake(d):
    y = build_year(d)
    if d['id'] == 'S10' or not y: return ['A', 'Build year not known']
    if y < 1981: return ['P', f'Built {y}, before the June 1981 earthquake rules']
    if y <= 1982: return ['A', f'Built {y}: ask for the permit date, the rules changed in June 1981']
    if concrete(d) or steel(d): return ['C', f'Built {y}, after the 1981 rules']
    if y <= 2000: return ['A', f'Timber from {y}: after the 1981 rules, but before the stricter ones of June 2000' if y < 2000 else 'Built 2000: ask if before or after the June rules']
    return ['C', f'Built {y}, after the stricter 2000 rules']


def floor_area(d):
    b = d['fields'].get('Building', '')
    if d['id'] == 'S25': return 59.6
    if d['id'] == 'S10': return 35
    m = re.search(r'(\d+(?:\.\d+)?) m²', b)
    return float(m.group(1)) if m else None


def costs(d, n):
    p, f = d['price_yen_m'], d['fields'].get('Price / all-in', '')
    m = re.search(r'≈¥([\d.]+)M (?:buying costs|for costs)', f)
    stated = float(m.group(1)) if m else round(p * .08, 2)
    if d['id'] == 'B4': stated = round(p * .045, 2)
    work = max(0.3, d['allin_yen_m'] - p - stated)
    fee = 0 if d['id'] in NO_FEE else (0.33 if p <= 8 else p * .033 + .066)
    if d['id'] == 'S26': fee = .33
    if d['id'] in HALF_FEE: fee /= 2
    buy = [rnd(fee + p * .015 + .15), rnd(fee + p * .03 + .4)]
    fix = [8, 12] if d['id'] == '9' else [rnd(work * .8), rnd(max(work * 1.5, work + .5))]
    lo, hi = p + buy[0] + fix[0], p + buy[1] + fix[1]
    lo, hi = min(lo, d['allin_yen_m']), max(hi, d['allin_yen_m'])
    wood = not (concrete(d) or steel(d))
    ut = n['checks'].get('util', ['A', ''])[1].lower()
    septic = 'septic' in ut and 'sewer or septic' not in ut
    sewer = 'public sewer' in ut
    rows = [['Property tax', max(20, p * 6), max(40, p * 14)],
            ['Fire and storm insurance', 40 if wood else 30, 150 if wood else 90],
            ['Power, water and internet, even when empty', 100, 200],
            ['Monthly check while you are away', 60, 300],
            ['Small repairs, salt and storm wear', 100, 300],
            ['Resident tax and a tax contact in Japan', 5, 60]]
    if septic: rows.append(['Septic tank service', 40, 70])
    elif not sewer: rows.append(['Septic tank service, if it has one', 0, 70])
    if d['id'] in FIXED: rows.append([FIXED[d['id']][1][:1].upper() + FIXED[d['id']][1][1:], FIXED[d['id']][0], FIXED[d['id']][0]])
    rows = [[a, int(round(b / 5) * 5), int(round(c / 5) * 5)] for a, b, c in rows]
    return dict(buy=buy, fix=fix, total=[rnd(lo), rnd(hi)], year=[sum(r[1] for r in rows), sum(r[2] for r in rows)],
                rows=rows, estate=d['id'] in ESTATE)


def away(d):
    c, i = d.get('category'), d['id']
    salt = 'very high, front row' if c in ('beachfront', 'beachfront_over') else 'high' if c in ('seaview', 'seaview_partial', 'beachwalk') else 'moderate: ask how far the sea is'
    if i in NEAR_SEA: salt = 'high'
    if d['region'] == 'Okinawa' or i == 'B4': storm = 'Direct typhoon hits from July to October. Someone must close the shutters and check afterwards.'
    elif i in SNOW: storm = 'Winter storms and snow. Water pipes must be drained or heated.'
    elif i in CALM: storm = 'Fewer typhoons than the open coast, but still check after each one.'
    else: storm = 'Typhoons can hit from August to October. Have someone check after each one.'
    who = CARETAKER.get(i, 'No caretaker found yet. Ask the agent to suggest one.')
    return dict(salt=salt, storm=storm, who=who)


def main():
    j = json.load(open(LIST, encoding='utf-8')); N = notes()
    haz = json.load(open(HAZ, encoding='utf-8')) if os.path.exists(HAZ) else {}
    live = [d for d in j['listings'] if d.get('status_code') == 'live' and not d.get('deleted')]
    ppm = {}
    for d in live:
        a = floor_area(d)
        if a: ppm[d['id']] = d['price_yen_m'] * 1000 / a
    med = {r: statistics.median([ppm[d['id']] for d in live if d['region'] == r and d['id'] in ppm]) for r in {d['region'] for d in live}}
    cnt = {r: sum(1 for d in live if d['region'] == r and d['id'] in ppm) for r in med}
    missing = [d['id'] for d in live if d['id'] not in N]
    prev = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    out = {}
    for d in live:
        if d['id'] in missing: continue
        old = prev.get(d['id'])
        n = N[d['id']]; i = d['id']
        ck = {k: n['checks'].get(k) or ['A', ''] for k in KEYS}
        if 'quake' not in n['checks']: ck['quake'] = quake(d)
        hist = (old or {}).get('history') or [list(h) for h in HISTORY.get(i, [])] or [[d.get('found') or d.get('added'), d['price_yen_m']]]
        if hist[-1][1] != d['price_yen_m']: hist.append([j['updated'], d['price_yen_m']])
        h = haz.get(i)
        if h: h = dict({k: v for k, v in h.items() if k != 'at'}, doubt=i in PIN_DOUBT)
        out[i] = dict(why=n['why'], trade=n['trade'], notfor=n['notfor'], traffic=n['traffic'], car=n['car'], checks=ck,
                         cost=costs(d, n), away=away(d), history=hist, market=MARKET.get(i, ''),
                         ppm=dict(own=round(ppm[i]), median=round(med[d['region']]), n=cnt[d['region']]) if i in ppm else None,
                         hazard=h)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if missing: print('WRITE A LINE IN tools/notes.txt FOR:', ' '.join(missing))
    nh = [d['id'] for d in live if d['id'] not in haz]
    if nh: print(f'no hazard data yet for {len(nh)} houses (run tools/hazard.py)')
    return bool(missing)


if __name__ == '__main__': sys.exit(main())
