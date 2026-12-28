"""Money helpers shared by the WA tools. All prices are Australian dollars, with US dollars in brackets."""
import math, re
FX = 0.6517        # US dollars per Australian dollar (24 Dec 2026)
BUDGET = 984720    # 600,000 euros all-in at 1.6412 (24 Dec 2026)
EXTRA = 4000       # settlement agent, registration and inspections (estimate)
TOP = 940000       # about the highest price that fits the budget


def usd(v, fx=FX):
    v *= fx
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
    if not p: return f'**{pt}.** The agent gives no price, so the all-in cost is not known. The highest price that fits the budget is about {aud(TOP)}.'
    left = BUDGET - allin(p)
    return dollars(f'**{pt}. All-in about {aud(allin(p))}** = price + {aud(duty(p))} transfer duty at the local-buyer rate + {aud(EXTRA)} for settlement agent, registration and inspections (my estimate). '
                   + (f'{aud(left)} would be left under the {aud(BUDGET)} budget.' if left >= 0 else f'{aud(-left)} over the {aud(BUDGET)} budget.'))
