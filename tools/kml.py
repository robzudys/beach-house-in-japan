import json,sys,html,re
j=json.load(open(sys.argv[1],encoding='utf-8'))
def clean(s): return re.sub(r'\*\*(.+?)\*\*',r'\1',s or '')
pm=[]
for d in j['listings']:
    if d.get('deleted'): continue  # deleted by the owner on the map
    f=d['fields']; desc=f"Price ¥{d['price_yen_m']}M (${d['price_usd_k']}k) | All-in ≈¥{d['allin_yen_m']}M (${d['allin_usd_k']}k)\nFound: {d.get('found') or 'not recorded'}\n"
    for k in ['Building','Beach','Sea view','Living there','School','Hospital','Shops','Surf','Dive','Water','Rental','Risk']:
        if k in f: desc+=f"\n{k}: {clean(f[k])}\n"
    desc+='\n'+'\n'.join(l['url'] for l in d['links'])
    pm.append(f"<Placemark><name>{html.escape(d['id']+'. '+d['title'])} – ${d['allin_usd_k']}k all-in</name><description>{html.escape(desc)}</description><Point><coordinates>{d['lng']},{d['lat']},0</coordinates></Point></Placemark>")
open(sys.argv[2],'w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Japan beach houses '+j['updated']+'</name>'+''.join(pm)+'</Document></kml>')
