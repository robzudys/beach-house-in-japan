"""Money helpers shared by the WA tools. All prices are Australian dollars, with US dollars in brackets."""
import math, re
FX = 0.6517        # US dollars per Australian dollar (24 Dec 2026)
LIMIT = 1534448    # the limit since 29 Dec 2026: US$1,000,000 all-in at FX
BUDGET = 984720    # the first budget, 600,000 euros all-in at 1.6412 (24 Dec 2026); above it a house goes in the "higher budget" category
EXTRA = 4000       # settlement agent, registration and inspections (estimate)
TOP = 1463000      # about the highest price that fits LIMIT
TOP1 = 940000      # about the highest price that fits BUDGET


def usd(v, fx=FX):
    v *= fx
    if v >= 999500: return '$' + ('%.2f' % (v / 1e6)).rstrip('0').rstrip('.') + 'm'
    return '$%dk' % round(v / 1000) if v >= 10000 else '$' + format(int(round(v / 10) * 10) if v >= 100 else int(round(v)), ',')


def aud(v): return f'A${round(v):,} ({usd(v)})'


def dollars(t):
    """Adds the US dollar amount in brackets after every A$ amount in a sentence."""
    def f(m):
        if re.match(r' ?\(\$|,\d| to A\$|s\b', t[m.end():]): return m.group(0)
        return m.group(0) + ' (' + usd(int(m.group(1).replace(',', ''))) + ')'
    return re.sub(r'A\$(\d[\d,]*\d|\d)', f, t)


def duty(p):
    """WA general rate of transfer duty for a local buyer (table checked 28 Dec 2026)."""
    for lo, base, rate in ((725000, 28453, 5.15), (360000, 11115, 4.75), (150000, 3135, 3.8)):
        if p > lo: return round(base + rate * math.ceil((p - lo) / 100))


def allin(p): return p + duty(p) + EXTRA


def price_text(p, pt):
    """The 'Price / all-in' field of a card. p is None when the agent gives no price."""
    if not p: return f'**{pt}.** The agent gives no price, so the all-in cost is not known. About {aud(TOP1)} is the highest price for the first budget of {aud(BUDGET)} all-in, and about {aud(TOP)} for the full limit of {aud(LIMIT)}.'
    a = allin(p)
    if a <= BUDGET: end = f'{aud(BUDGET - a)} would be left under the first budget of {aud(BUDGET)}.'
    elif a <= LIMIT: end = f'{aud(a - BUDGET)} above the first budget of {aud(BUDGET)}, and {aud(LIMIT - a)} under the full limit of {aud(LIMIT)}.'
    else: end = f'{aud(a - LIMIT)} over the full limit of {aud(LIMIT)}.'
    return dollars(f'**{pt}. All-in about {aud(a)}** = price + {aud(duty(p))} transfer duty at the local-buyer rate + {aud(EXTRA)} for settlement agent, registration and inspections (my estimate). ' + end)
