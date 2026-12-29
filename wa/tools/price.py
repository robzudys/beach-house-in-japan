"""Changes the price of one house in listings.json and everything that depends on it.

  python3 wa/tools/price.py ID PRICE "price wording"     e.g. price.py 18 879000 "Offers over A$879,000"
  python3 wa/tools/price.py ID none "Offers invited"     when the advert gives no figure

When the wording is not a plain figure, say what is used: "Mid A$900,000s (A$950,000 used here)".
Run enrich.py afterwards: it adds the change to the price history.
"""
import json, os, sys
from money import LIMIT, allin, price_text
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'listings.json')
i, p, pt = sys.argv[1:4]; p = None if p == 'none' else int(p.replace(',', ''))
j = json.load(open(F, encoding='utf-8')); d = next(x for x in j['listings'] if x['id'] == i)
old = d['price_aud']
d.update(price_aud=p, price_text=pt, allin_aud=allin(p) if p else None, over_budget=bool(p and allin(p) > LIMIT))
d['fields']['Price / all-in'] = price_text(p, pt)
json.dump(j, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"{i} {d['title']}: {old} -> {p}, all-in {d['allin_aud']}, over the limit: {d['over_budget']}")
