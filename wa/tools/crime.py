"""Writes the Crime field of every house from tools/data/crime.json. Information only, never a filter.

  python3 wa/tools/crime.py     reads listings.json, sets fields['Crime'], reports suburbs without figures

Figures: WA Police crime report by suburb, year July to June (see tools/crime_query.js for reading a new suburb or a new year).
Residents: 2021 census. areas_build.py uses the same data for the table in each guide.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / 'tools/data/crime.json').read_text(encoding='utf-8'))
ST = C['state']
rate = lambda n, r: n / r * 1000
STATE, STATE_B = round(rate(ST['total'], ST['residents'])), round(rate(ST['burglary'], ST['residents']), 1)
NOTES = {'growing': ' The suburb has grown since the census, so the true rate is probably lower.',
         'centre': ' It is a city centre: shops, offices and visitors push the rate up.'}
END = C['period'].split(' to ')[-1]


def suburb(h): return re.sub(r'\s*\(.*\)', '', h['title'].split(', ', 1)[-1])


def level(r): return 'below' if r < STATE * .85 else 'above' if r > STATE * 1.15 else 'close to'


def text(name):
    s = C['suburbs'].get(name)
    if not s: return None
    t, r = s['totals'], rate(s['totals'][-1], s['residents'])
    return (f"{name}, year to {END}: {t[-1]:,} offences recorded by police ({t[-2]:,} the year before), about {r:.0f} for every 1,000 residents, {level(r)} the state's {STATE}. "
            f"Burglaries {s['burglary']} ({rate(s['burglary'], s['residents']):.1f} per 1,000, state {STATE_B}), stolen vehicles {s['car_theft']}, other thefts {s['theft']}, "
            f"property damage {s['damage']}, assaults outside the family {s['assault']}, robberies {s['robbery']}.{NOTES.get(s.get('note'), '')} "
            f"Source: [WA Police]({C['source']}); residents from the 2021 census.")


def main():
    p = ROOT / 'listings.json'; j = json.loads(p.read_text(encoding='utf-8')); missing = set()
    for h in j['listings']:
        t = text(suburb(h))
        if t: h['fields']['Crime'] = t
        else: missing.add(suburb(h)); h['fields']['Crime'] = 'Police figures for this suburb not looked up yet.'
    p.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding='utf-8')
    if missing: print('NO CRIME FIGURES FOR:', ', '.join(sorted(missing)), '(see tools/crime_query.js)')
    return bool(missing)


if __name__ == '__main__': sys.exit(main())
