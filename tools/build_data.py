import json, re, sys, copy
cards=json.load(open(sys.argv[1],encoding='utf-8'))
C={'1':(26.700,128.005),'2':(24.823,125.176),'3':(26.163,127.812),'4':(24.468,124.268),'5':(26.452,127.793),
'6':(26.652,127.862),'7':(26.528,128.040),'8':(24.878,125.290),'9':(26.708,127.822),
'K1':(31.825,131.437),'K2':(31.770,131.447),'K3':(31.776,131.441),'K4':(32.430,131.650),'K5':(31.478,131.100),
'K6':(31.335,130.950),'K7a':(31.205,130.640),'K7b':(31.190,130.540),'K8':(32.700,128.840),'K9':(33.720,129.672),
'K10':(33.515,130.080),'K11':(33.420,129.800),'K12a':(32.460,130.190),'K12b':(32.530,130.300),'K13':(32.800,131.905),
'M1':(35.370,140.370),'M2':(34.712,138.975),'M3':(33.690,135.370),'M4':(33.200,133.180)}
REG={'':'Okinawa'}
def region(c):
    i=c['id']
    if i.isdigit(): return 'Okinawa'
    if i.startswith('K'): return 'Kyushu'
    return 'Mainland'
money=re.compile(r'¥([\d.]+)M \(\$(\d+)k\) / ≈¥([\d.]+)(?:–[\d.]+)?M \(\$(\d+)(?:–\d+)?k\)')
links=re.compile(r'\[([^\]]+)\]\((https?://[^)]+)\)')
out=[]
for c in cards:
    f=c['fields']; pa=f.get('Price / all-in','')
    ms=money.findall(pa); ls=links.findall(f.get('Live link',f.get('Live links','')))
    base={'id':c['id'],'title':c['title'],'region':region(c),'area':c['area'],'area_notes':c['area_notes'],'fields':f,'links':[{'label':a,'url':b} for a,b in ls]}
    if c['id'] in ('K7','K12'):
        names=['Yamagawa','Kaimon'] if c['id']=='K7' else ['Saitsu','Akasaki']
        for k,(nm,m) in enumerate(zip(names,ms)):
            d=copy.deepcopy(base); sid=c['id']+'ab'[k]
            d.update(id=sid,title=c['title'].split(' and ')[k] if c['id']=='K7' else ['Amakusa Saitsu (才津)','Ariake Akasaki (有明 赤崎)'][k],
              price_yen_m=float(m[0]),price_usd_k=int(m[1]),allin_yen_m=float(m[2]),allin_usd_k=int(m[3]),
              links=[l for l in base['links'] if nm in l['label']], lat=C[sid][0], lng=C[sid][1])
            out.append(d)
    else:
        m=ms[0]
        base.update(price_yen_m=float(m[0]),price_usd_k=int(m[1]),allin_yen_m=float(m[2]),allin_usd_k=int(m[3]),lat=C[c['id']][0],lng=C[c['id']][1])
        out.append(base)
for d in out:
    d['status']='listed (checked 20 Dec 2026)'; d['found']='2026-12-20'; d['added']='2026-12-20'; d['over_budget']=d['allin_usd_k']>150
json.dump({'updated':'2026-12-20','fx_yen_per_usd':162,'budget_usd_allin':150000,'listings':out},open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for d in out: print(d['id'],d['title'][:30],d['price_yen_m'],d['allin_usd_k'],len(d['links']))
