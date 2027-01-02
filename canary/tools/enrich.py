"""Builds plus.json: summary, costs, checklist, price check, traffic, year-round notes and hazards for every live house.

  python3 canary/tools/enrich.py     reads listings.json (never changes it) and rewrites plus.json

Inputs: tools/notes.txt (one hand-written line per house) and tools/data/hazard.json (made with tools/hazard.js).
A live house without a line in notes.txt is reported: write the line, then run this again.
Money is in euros. All of it is an estimate.
"""
import json, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, '..', 'listings.json')
OUT = os.path.join(HERE, '..', 'plus.json')
HAZ = os.path.join(HERE, 'data', 'hazard.json')

KEYS = ['land', 'licence', 'zone', 'struct', 'util', 'pool', 'debts', 'ref', 'buyer']
REF = {'6': 573000}                                # official tax reference value, where it is known and above the price
ESTATE = {'9', '16', '20', '21', '25', '33', '35', '37', '40', '54', '58', '59', '62', '63', '67', '68', '69', '70', '71', '72', '73'}                         # in a resort urbanisation: a community fee is likely, amount unknown
MARKET = {'51': 'Advert last edited 26 November 2026.', '52': 'Advert last edited 24 December 2026.', '53': 'Advert last edited 11 June 2026: it may be stale.', '54': 'Advert last edited 23 November 2026. A second agent asks €530,000.', '55': 'Advert last edited 15 October 2026.', '56': 'Advert last edited 16 October 2026.', '57': 'On Kyero for about three months; the agent says the price was reduced.', '58': 'On Kyero for about two months.', '59': 'On Kyero for about nine months.', '60': 'Adverts last edited 25 and 30 November 2026.', '61': 'Advert last edited 20 October 2026.', '62': 'On Kyero for about a year.', '63': 'Advert last edited 13 December 2026. A second agent asks €500,000.', '64': 'On Kyero for about nine months.', '65': 'Advert last edited 31 December 2026. Three agents carry it; one says the price is negotiable.', '66': 'On Kyero for more than three years: it may be stale.', '67': 'Advert last edited 27 November 2026.', '68': 'Advert last edited 12 November 2026.', '69': 'Advert last edited 28 December 2026.', '70': 'Advert last edited 18 June 2026; on Kyero for about ten months.', '71': 'Advert last edited 31 December 2026.', '72': 'Advert last edited 13 July 2026: it may be stale.', '73': 'On Kyero for about a year; the text quotes €510,000, the headline €525,000.', '74': 'Advert last edited 4 December 2026.', '75': 'Advert last edited 16 October 2026; on Kyero for about nine months.', '76': 'Advert last edited 26 October 2026.', '77': 'On Kyero for about four months.', '78': 'Advert last edited 6 August 2026: it may be stale.', '79': 'On Kyero for about eight months.', '80': 'Advert last edited 18 December 2026.', '81': 'Adverts last edited 14 and 21 December 2026.', '82': 'Advert last edited 4 December 2026.', '83': 'Advert last edited 2 October 2026.', '84': 'On Kyero for more than a year: it may be stale.', '50': 'On Kyero for about three months.', '49': 'New advert, last edited 30 December 2026.', '46': 'New advert, last edited 29 December 2026.', '47': 'On Kyero for about two months.', '48': 'On Kyero for about two months.', '41': 'Advert last edited 16 November 2026.', '42': 'Advert last edited 28 October 2026.', '43': 'Advert last edited 28 December 2026.', '44': 'Advert last edited 7 October 2026.', '45': 'Advert last edited 1 December 2026. Its low advert number suggests it was first listed some years ago.', '2': 'An older advert on another portal for what looks like the same house asks €575,000. The advert photos date from November 2026.', '1': 'The advert photos date from 16 December 2026: a new listing.', '12': 'Two agents advertise this house: €540,000 on thinkSPAIN (photos from September 2026) and €519,000 on yaencontre (edited 10 December 2026).', '14': 'The advert photos date from November 2026.', '19': 'The advert photos date from October 2026.',
          '4': 'Three price cuts so far, the last on 30 December 2026 to €475,000: the seller is moving.', '9': 'On Kyero since early December 2026.', '3': 'Advert last edited 11 December 2026.', '5': 'Advert last edited 23 December 2026.', '6': 'Advert last edited 21 December 2026.', '10': 'Advert last edited 21 December 2026.', '11': 'Advert last edited 15 December 2026.',
          '13': 'The advert was last edited in November 2026 and the photos look several years old, so it has probably been for sale a long time.', '15': 'The advert photos date from August 2025, so it has probably been for sale since then.',
          '16': 'Advertised for about six months.', '17': 'The advert photos date from August 2025, so it has probably been for sale since then.',
          '20': 'The advert photos date from April 2026.', '23': 'Advert last edited 14 November 2026.', '24': 'Advert last edited 16 September 2026; the price was raised, not cut.', '25': 'Advert last edited 6 November 2026.', '26': 'Advert last edited 25 November 2026.', '27': 'Advert last edited 5 November 2026.', '29': 'New on thinkSPAIN on 27 December 2026; other portals have carried it longer. A second agent advertises it on yaencontre at €475,000 (last edited 29 December 2026); thinkSPAIN still shows €489,000.', '30': 'The advert photos date from 5 December 2026: a new listing.', '31': 'The advert photos date from 2 December 2026: a new listing.', '32': 'A second agent advertises what the photos show to be the same house at €510,000. The cheaper advert dates from February 2026.', '33': 'The advert photos date from October 2026.', '34': 'Advert last edited 30 October 2026.', '35': 'Advert last edited 22 December 2026.', '36': 'Advert last edited 21 December 2026.', '37': 'Advert last edited 9 October 2026.', '38': 'Advert last edited 30 November 2026.', '39': 'Advert last edited 9 October 2026.', '40': 'Several identical villas are offered by two agents at €365,000 and €380,000; built in 2008 and still unsold.', '8': 'The advert photos date from July 2026.'}
HISTORY = {'29': [['2026-12-29', 489000], ['2026-12-30', 475000]], '12': [['2026-12-26', 540000], ['2026-12-29', 519000]], '4': [['earlier', 499500], ['2026-12-26', 488700], ['2026-12-28', 484500], ['2026-12-31', 475000]], '13': [['2026-12-26', 549000], ['2026-12-28', 499000]], '21': [['earlier', 410000], ['2026-12-28', 400000]], '24': [['earlier', 465000], ['2026-12-28', 470000]], '25': [['earlier', 720000], ['2026-12-28', 510000]], '26': [['earlier', 750000], ['2026-12-28', 449000]]}
# which side of the island the house is on: n = cloudy trade-wind side, s = dry lee side, e = east coast, dry = Lanzarote and Fuerteventura
SIDE = {'1': 'n', '3': 'n', '4': 'n', '6': 'n', '10': 'n', '14': 'n', '18': 'n', '5': 's', '9': 's', '17': 's', '19': 's', '11': 'e', '13': 'e', '21': 'e', '22': 'e', '23': 'e', '24': 'e', '25': 'e', '26': 'n', '27': 'n', '30': 'n', '31': 'n', '33': 'n', '34': 'n', '35': 'e', '41': 'n', '42': 'n', '43': 's', '44': 's', '45': 'e', '46': 'n', '47': 's', '48': 'n', '49': 'n'}
COAST = {'9', '16', '20', '32', '40', '50', '54', '60', '63', '68', '71', '83'}                          # within about 1 km of the sea


def r(x, step): return int(round(x / step) * step)


def dollars(t, fx):
    """Adds the US dollar amount in brackets after every euro amount in a sentence."""
    def usd(m):
        rest = t[m.end():]
        if re.match(r' ?\(\$| to €|[\d,]\d', rest): return m.group(0)
        v = int(m.group(0)[1:].replace(',', '')) * fx
        return m.group(0) + (' ($%dk)' % round(v / 1000) if v >= 10000 else ' ($%s)' % format(int(round(v / 10) * 10), ','))
    return re.sub(r'€\d[\d,]*\d|€\d', usd, t)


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


def num(pat, d):
    m = re.search(pat, d['fields'].get('Building', ''))
    return int(m.group(1).replace(',', '')) if m else None


def build_year(d): return num(r'built (\d{4})', d)
def floor_area(d): return num(r'([\d,]+) m² built', d)
def plot(d): return num(r'on a ([\d,]+) m² plot', d)


def struct(d):
    y = build_year(d)
    if not y: return ['A', 'Build year not given']
    if y < 1980: return ['A', f'Built {y}: ask for a structural and wiring survey']
    if y < 2007: return ['A', f'Built {y}: ask for the energy certificate and any survey']
    return ['C', f'Built {y}, under the 2006 building code']


def costs(d, n):
    p, w = d['price_eur'], d['works_eur']
    tax = .065 * max(p, REF.get(d['id'], 0))
    buy = [r(tax + p * .008 + 2300, 100), r(tax + p * .0135 + 5100, 100)]      # tax + lawyer + notary, registry, survey, agent for the paperwork
    fix = [r(w * .8, 1000), r(max(w * 1.5, w + 10000), 1000)]
    lo, hi = p + buy[0] + fix[0], p + buy[1] + fix[1]
    lo, hi = min(lo, d['allin_eur']), max(hi, d['allin_eur'])
    rows = [['Property tax (IBI) and rubbish tax', max(450, p * .0012), p * .0035 + 200],
            ['Home insurance', 350, 900],
            ['Power, water and internet', 2400, 4800],
            ['Pool upkeep', 800, 2400],
            ['Repairs and upkeep', p * .005, p * .012]]
    if (plot(d) or 0) >= 2000: rows.append(['Garden and land upkeep', 600, 2400])
    z = n['checks'].get('zone', ['A', ''])
    if 'rustic' in z[1].lower() or (plot(d) or 0) >= 2000: rows.append(['Septic tank emptying, if it has one', 0, 300])
    rows = [[a, r(b, 50), r(c, 50)] for a, b, c in rows]
    return dict(buy=buy, fix=fix, total=[r(lo, 1000), r(hi, 1000)], year=[sum(x[1] for x in rows), sum(x[2] for x in rows)],
                rows=rows, estate=d['id'] in ESTATE)


def climate(d, elev):
    i, isl = d['id'], d['region']
    side = 'dry' if isl in ('Lanzarote', 'Fuerteventura') else SIDE.get(i, 'n')
    h = f'About {elev} m above the sea. ' if elev is not None else ''
    if side == 'dry':
        w = h + 'Dry and sunny all year with almost no rain, but windy: the trade wind blows hard from May to September. Very little shade or greenery, and gardens need watering.'
    elif elev is not None and elev >= 600:
        w = h + ('Clearly cooler than the coast. In winter expect cloud, mist and damp, with nights under 10°C: you will want heating and dehumidifiers.' if side == 'n'
                 else 'High on the dry side: sunny but clearly cooler than the coast, with cold winter nights. You will want heating.')
    elif side == 'n':
        w = h + 'On the trade-wind side: mild all year and green, but often under cloud, mostly in summer mornings and in winter. Some damp indoors: plan for dehumidifiers.'
    elif side == 'e':
        w = h + 'East side: more sun than the north, more wind than the south-west, mild all year.'
    else:
        w = h + 'On the dry side: sunny most days of the year and warm in winter. Hot in summer, and gardens need watering.'
    storm = 'Calima (Saharan dust and heat) comes several times a year. Winter Atlantic storms now and then bring a day or two of heavy rain and wind, and ravines can run.'
    if side == 'dry': storm = 'Strong trade wind much of the summer. Calima (Saharan dust and heat) several times a year. Rain is rare but can flood roads when it comes.'
    salt = 'high: close to the sea, so metal, paint and air conditioners wear faster' if i in COAST else \
           'moderate: the wind carries salt and sand inland' if side == 'dry' else 'low to moderate at this distance from the sea'
    return dict(weather=w, storm=storm, salt=salt)


def main():
    j = json.load(open(LIST, encoding='utf-8')); N = notes()
    haz = json.load(open(HAZ, encoding='utf-8')) if os.path.exists(HAZ) else {}
    live = [d for d in j['listings'] if d.get('status_code') == 'live' and not d.get('deleted')]
    ppm = {d['id']: d['price_eur'] / floor_area(d) for d in live if floor_area(d)}
    med = {x: statistics.median([ppm[d['id']] for d in live if d['region'] == x and d['id'] in ppm] or [0]) for x in {d['region'] for d in live}}
    cnt = {x: sum(1 for d in live if d['region'] == x and d['id'] in ppm) for x in med}
    missing = [d['id'] for d in live if d['id'] not in N]
    prev = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    out = {}
    for d in live:
        i = d['id']
        if i in missing: continue
        n = N[i]
        ck = {k: n['checks'].get(k) or ['A', ''] for k in KEYS}
        if 'struct' not in n['checks']: ck['struct'] = struct(d)
        if 'ref' not in n['checks']: ck['ref'] = ['A', 'Ask for the official reference value before any offer: tax is charged on it when it is above the price']
        if 'buyer' not in n['checks']: ck['buyer'] = ['A', 'In October 2026 the Canary government proposed limiting purchases to people with 10 years of residence. We found no sign that it is in force: have a lawyer confirm before any deposit']
        hist = (prev.get(i) or {}).get('history') or [list(h) for h in HISTORY.get(i, [])] or [[d.get('found') or d.get('added'), d['price_eur']]]
        if hist[-1][1] != d['price_eur']: hist.append([j['updated'], d['price_eur']])
        h = haz.get(i)
        D = lambda t: dollars(t, j.get('fx_usd_per_eur', 1.07))
        ck = {k: [v[0], D(v[1])] for k, v in ck.items()}
        out[i] = dict(why=D(n['why']), trade=D(n['trade']), notfor=D(n['notfor']), traffic=n['traffic'], car=n['car'], checks=ck,
                      cost=costs(d, n), climate=climate(d, (h or {}).get('elev')), history=hist, market=D(MARKET.get(i, '')),
                      ppm=dict(own=round(ppm[i]), median=round(med[d['region']]), n=cnt[d['region']]) if i in ppm and cnt[d['region']] > 1 else None,
                      hazard={k: v for k, v in h.items() if k != 'at'} if h else None)
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if missing: print('WRITE A LINE IN tools/notes.txt FOR:', ' '.join(missing))
    nh = [d['id'] for d in live if d['id'] not in haz]
    if nh: print(f'no hazard data yet for {len(nh)} houses (see tools/hazard.js)')
    return bool(missing)


if __name__ == '__main__': sys.exit(main())
