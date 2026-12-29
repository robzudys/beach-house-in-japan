#!/usr/bin/env python3
"""Crime figures for the house cards and the area guides.

Data: tools/data/crime.json (Interior Ministry quarterly crime balance; residents from INE).
Every house in listings.json has `muni`, the municipality it stands in, spelled as in crime.json
(`places` for towns over 20,000 people, `small` for the others).
Run this file after adding a house: it writes the `Crime` field of every card.
areas_build.py imports guide() for the "Crime and safety" section of each guide.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / 'tools/data/crime.json').read_text(encoding='utf-8'))
P, REST, SMALL = C['places'], C['rest'], C['small']
PERIOD = C['period']
rate = lambda d, k='conv': d[k][1] / d['pop'] * 1000
R0 = lambda x: f'{x:.0f}'
R1 = lambda x: f'{x:.1f}'
CAN, ESP = R0(rate(P['Canary Islands'])), R0(rate(P['Spain']))
ESP_DOM, CAN_DOM = R1(rate(P['Spain'], 'dom')), R1(rate(P['Canary Islands'], 'dom'))
SRC = "Source: Spain's Interior Ministry, crime balance for the third quarter of 2026."


def change(d):
    a, b = d['conv']
    pc = (b - a) / a * 100
    if abs(pc) < 1.5:
        return f'about the same as in {C["compared"]}'
    return f'{abs(pc):.0f}% {"more" if pc > 0 else "fewer"} than in {C["compared"]}'


def town(m, short=False):
    """One or two sentences on a municipality."""
    if m in P:
        d = P[m]
        s = (f'{m} municipality: {d["conv"][1]:,} crimes recorded from {PERIOD}, about {R0(rate(d))} for every 1,000 residents '
             f'(Canary Islands {CAN}, Spain about {ESP}), {change(d)}. Of these, {d["dom"][1]} {"was a home burglary" if d["dom"][1] == 1 else "were home burglaries"} '
             f'({R1(rate(d, "dom"))} per 1,000 residents; Spain {ESP_DOM}), {d["rv"][1]} {"was a robbery" if d["rv"][1] == 1 else "were robberies"} with violence, '
             f'and {100 * d["hur"][1] / d["conv"][1]:.0f}% were thefts without force.')
        if m in C['tourist']:
            s += ' The rate is counted per resident, so the many tourists push it up: much of it is theft in the resorts.'
        return s
    isl, pop = SMALL[m]
    r = REST[isl]
    s = (f'{m} has fewer than 20,000 residents ({pop:,}), so the Interior Ministry publishes no crime figure for it. '
         f'The small towns of {isl} together recorded about {R0(r["conv"][1] / r["pop"] * 1000)} crimes for every 1,000 residents from {PERIOD} '
         f'(our sum: the island total less the towns published; {isl} as a whole {R0(rate(P[isl]))}, Canary Islands {CAN}, Spain about {ESP}).')
    if m in C['resort_small']:
        s += f' {C["resort_small"][m]} is a resort, where theft from visitors is the usual problem.'
    return s


def card(m):
    tail = (' These are figures for the whole municipality, not for this street.' if m in P
            else ' Ask neighbours and the Guardia Civil post about break-ins in this street.')
    return town(m) + tail + ' ' + SRC


def guide(munis):
    """Paragraphs for the guide's Crime and safety section."""
    out = [town(m) for m in munis if m in P]
    small = [m for m in munis if m in SMALL]
    if len(small) == 1:
        out.insert(0, town(small[0]))
    elif small:
        isl0 = SMALL[small[0]][0]
        r = REST[isl0]
        names = ', '.join(f'{m} ({SMALL[m][1]:,} residents)' for m in small[:-1]) + f' and {small[-1]} ({SMALL[small[-1]][1]:,})'
        s = (f'{names} each have fewer than 20,000 residents, so the Interior Ministry publishes no crime figures for them. '
             f'The small towns of {isl0} together recorded about {R0(r["conv"][1] / r["pop"] * 1000)} crimes for every 1,000 residents from {PERIOD} '
             f'(our sum: the island total less the towns published; {isl0} as a whole {R0(rate(P[isl0]))}, Canary Islands {CAN}, Spain about {ESP}).')
        for m in small:
            if m in C['resort_small']:
                s += f' {C["resort_small"][m]} is a resort, where theft from visitors is the usual problem.'
        out.insert(0, s)
    isl = P[munis[0]]['island'] if munis[0] in P else SMALL[munis[0]][0]
    i = P[isl]
    out.append(f'{isl} as a whole recorded {i["conv"][1]:,} crimes in those nine months, about {R0(rate(i))} for every 1,000 residents, '
               f'with {i["dom"][1]} home burglaries and {i["hom"][1]} killing{"" if i["hom"][1] == 1 else "s"}. '
               f'Home burglary is rarer in the Canary Islands than on the mainland: {CAN_DOM} for every 1,000 residents against {ESP_DOM} in Spain as a whole.')
    out.append('How to read these numbers: they are crimes reported to the police, without online fraud, counted for a whole municipality and divided by its residents. '
               'They say nothing about one street, and in resort towns the visitors are victims too but are not counted as residents. '
               'The ministry publishes figures only for towns with more than 20,000 people.')
    out.append('Police say the homes most at risk are holiday lets and houses left empty, mainly from July to September, and that thieves watch for signs that nobody is in. '
               'Squatting worries many owners: police recorded 596 reports in the Canary Islands in 2025, 10% fewer than in 2024. '
               'A house that is lived in all year is a less likely target than one left empty; an empty or unfinished house needs an alarm and someone to look in.')
    out.append('Not confirmed: we found no official figures for single villages or streets. Ask the neighbours, the town\'s local police and the agent what has happened nearby.')
    return out


def sources():
    return [C['source']] + C['pop_source'] + C['other_sources']


if __name__ == '__main__':
    p = ROOT / 'listings.json'
    L = json.loads(p.read_text(encoding='utf-8'))
    for h in L['listings']:
        m = h.get('muni')
        if not m or (m not in P and m not in SMALL):
            raise SystemExit(f"house {h['id']}: set `muni` to a name in tools/data/crime.json (got {m!r})")
        f = h['fields']
        f.pop('Crime', None)
        new = {}
        for k, v in f.items():
            new[k] = v
            if k == 'Shops':
                new['Crime'] = card(m)
        h['fields'] = new
    p.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"Crime field written on {len(L['listings'])} houses.")
