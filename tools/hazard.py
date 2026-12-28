"""Looks up tsunami, storm surge, river flood and landslide data for every live house and writes tools/data/hazard.json.

  python3 tools/hazard.py [id ...]     no ids = every live house that is not in the file yet, or whose pin has moved
Sources: Hazard Map Portal Site tiles (disaportaldata.gsi.go.jp) and GSI elevation and evacuation-place tiles
(cyberjapandata.gsi.go.jp). Both hosts must be allowed on the machine that runs this. Needs Pillow.
Then run tools/enrich.py to copy the result into plus.json.
"""
import io, json, math, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'hazard.json')
R = 'https://disaportaldata.gsi.go.jp/raster/'; G = 'https://cyberjapandata.gsi.go.jp/xyz/'
Z = 16; NEAR = 200
DEPTH = [((255, 255, 179), 'under 0.3 m'), ((247, 245, 169), 'under 0.5 m'), ((248, 225, 166), '0.5 to 1 m'), ((255, 216, 192), '0.5 to 3 m'),
         ((255, 183, 183), '3 to 5 m'), ((255, 145, 145), '5 to 10 m'), ((242, 133, 201), '10 to 20 m'), ((220, 122, 220), 'over 20 m')]
SLIDE = [('05_dosekiryukeikaikuiki', 'debris flow'), ('05_kyukeishakeikaikuiki', 'steep slope'), ('05_jisuberikeikaikuiki', 'landslip')]
# prefectures are not needed: a surge tile that is missing at zoom 9 around the house means no map is published there
cache = {}; unknown = {}


def get(url):
    if url in cache: return cache[url]
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'house-map/1.0'}), timeout=30) as r: b = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404: b = None; break
            if n == 3: raise
        except OSError:
            if n == 3: raise
        time.sleep(2 ** n)
    cache[url] = b
    return b


def img(url):
    b = get(url)
    if b is None: return None
    k = ('img', url)
    if k not in cache: cache[k] = Image.open(io.BytesIO(b)).convert('RGBA')
    return cache[k]


def px(lat, lng, z):
    n = 256 * 2 ** z; s = math.sin(math.radians(lat))
    return (lng + 180) / 360 * n, (.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def scan(base, lat, lng):
    """returns (value at the pin, [values within NEAR metres]) as RGBA pixels that are not transparent"""
    x, y = px(lat, lng, Z); mpp = 156543.03392 * math.cos(math.radians(lat)) / 2 ** Z; r = int(NEAR / mpp)
    pin, near = None, set()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r: continue
            X, Y = int(x) + dx, int(y) + dy
            im = img(f'{base}{Z}/{X // 256}/{Y // 256}.png')
            if im is None: continue
            c = im.getpixel((X % 256, Y % 256))
            if c[3] < 40: continue
            near.add(c[:3])
            if dx * dx + dy * dy <= 9 and pin is None: pin = c[:3]
            if dx == dy == 0: pin = c[:3]
    return pin, near


def depth(c):
    i = min(range(len(DEPTH)), key=lambda i: sum((a - b) ** 2 for a, b in zip(DEPTH[i][0], c)))
    if sum((a - b) ** 2 for a, b in zip(DEPTH[i][0], c)) > 300: unknown[c] = unknown.get(c, 0) + 1; return None
    return i


def layer(name, lat, lng):
    pin, near = scan(R + name + '/', lat, lng)
    n = [i for i in map(depth, near) if i is not None]; p = depth(pin) if pin else None
    return {'pin': DEPTH[p][1] if p is not None else None, 'near': DEPTH[max(n)][1] if n else None}


def published(name, lat, lng):
    """is there any coloured pixel of this layer within about 40 km?"""
    x, y = px(lat, lng, 9)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            im = img(f'{R}{name}/9/{int(x // 256) + a}/{int(y // 256) + b}.png')
            if im is not None and im.getextrema()[3][1] > 0: return True
    return False


def elev(lat, lng):
    for name, z in (('dem5a_png', 15), ('dem5b_png', 15), ('dem_png', 14)):
        x, y = px(lat, lng, z); im = img(f'{G}{name}/{z}/{int(x // 256)}/{int(y // 256)}.png')
        if im is None: continue
        r, g, b, _ = im.getpixel((int(x) % 256, int(y) % 256)); v = r * 65536 + g * 256 + b
        if v == 8388608: continue
        return round((v if v < 8388608 else v - 16777216) * .01, 1)


def shelter(lat, lng):
    x, y = px(lat, lng, 10); best = None
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            t = get(f'{G}skhb05/10/{int(x // 256) + a}/{int(y // 256) + b}.geojson')
            if not t: continue
            for f in json.loads(t)['features']:
                lo, la = f['geometry']['coordinates'][:2]
                m = math.hypot((la - lat) * 111320, (lo - lng) * 111320 * math.cos(math.radians(lat)))
                if best is None or m < best['m']: best = {'name': f['properties'].get('name', ''), 'm': int(round(m, -1))}
    return best if best and best['m'] <= 3000 else None


def urls(lat, lng):
    """every tile one house needs, so that they can be fetched side by side"""
    x, y = px(lat, lng, Z); r = NEAR / (156543.03392 * math.cos(math.radians(lat)) / 2 ** Z)
    t = {(int((x + a) // 256), int((y + b) // 256)) for a in (-r, 0, r) for b in (-r, 0, r)}
    names = ['04_tsunami_newlegend_data', '03_hightide_l2_shinsuishin_data', '01_flood_l2_shinsuishin_data'] + [s[0] for s in SLIDE]
    out = [f'{R}{n}/{Z}/{a}/{b}.png' for n in names for a, b in t]
    x, y = px(lat, lng, 10)
    out += [f'{G}skhb05/10/{int(x // 256) + a}/{int(y // 256) + b}.geojson' for a in (-1, 0, 1) for b in (-1, 0, 1)]
    x, y = px(lat, lng, 9)
    out += [f'{R}{names[1]}/9/{int(x // 256) + a}/{int(y // 256) + b}.png' for a in (-1, 0, 1) for b in (-1, 0, 1)]
    return out


def main():
    L = json.load(open(os.path.join(HERE, '..', 'listings.json'), encoding='utf-8'))['listings']
    out = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    for d in L:
        i, p = d['id'], [d['lat'], d['lng']]
        if d.get('status_code') != 'live' or d.get('deleted'): continue
        if (sys.argv[1:] and i not in sys.argv[1:]) or (not sys.argv[1:] and out.get(i, {}).get('at') == p): continue
        with ThreadPoolExecutor(8) as ex: list(ex.map(get, urls(*p)))
        h = {'at': p, 'tsunami': layer('04_tsunami_newlegend_data', *p), 'surge': layer('03_hightide_l2_shinsuishin_data', *p),
             'flood': layer('01_flood_l2_shinsuishin_data', *p), 'slide': {'pin': [], 'near': []}}
        h['surge']['covered'] = published('03_hightide_l2_shinsuishin_data', *p)
        for name, label in SLIDE:
            a, b = scan(R + name + '/', *p)
            if a: h['slide']['pin'].append(label)
            if b: h['slide']['near'].append(label)
        h['elev'] = elev(*p); h['shelter'] = shelter(*p)
        out[i] = h; print(i, json.dumps({k: v for k, v in h.items() if k != 'at'}, ensure_ascii=False), flush=True)
        json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for k in [k for k in cache if isinstance(k, tuple)]: del cache[k]
    if unknown: print('colours not in the depth table:', dict(sorted(unknown.items(), key=lambda x: -x[1])[:15]))


if __name__ == '__main__': main()
