import re, json, sys
src = open(sys.argv[1], encoding='utf-8').read().split('\n')
lines = src[72:481]  # ranked shortlist .. before Unverified
H = re.compile(r'^#{3,4} ((?:\d+|K\d+|M\d+))\. (.+)$')
AREA = re.compile(r'^### (?!\d|M\d)(.+)$')
cards=[]; cur=None; area=None; areanote=[]
for l in lines:
    m=H.match(l)
    if m:
        cur={'id':m.group(1),'title':m.group(2).strip(),'fields':{},'area':area,'area_notes':'\n'.join(areanote).strip()}
        cards.append(cur); continue
    a=AREA.match(l)
    if a and not l.startswith('####'):
        area=a.group(1).strip(); areanote=[]; cur=None; continue
    if l.startswith('## '):
        cur=None; area=None; areanote=[]; continue
    if cur and l.startswith('| ') and not l.startswith('| Field') and not l.startswith('|---'):
        parts=[p.strip() for p in l.strip().strip('|').split('|',1)]
        if len(parts)==2: cur['fields'][parts[0]]=parts[1]
    elif cur is None and area and l.strip():
        areanote.append(l)
json.dump(cards, open(sys.argv[2],'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(cards), [c['id'] for c in cards])
