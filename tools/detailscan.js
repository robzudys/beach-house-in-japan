window._scan=async(starts,detRe,pagRe,max)=>{window._sr=[];window._ss='run';window._sall=[];
const dec=async u=>{const r=await fetch(u);if(!r.ok)return '';const b=await r.arrayBuffer();let h=new TextDecoder('utf-8').decode(b);const m=h.slice(0,3000).match(/charset=["']?([\w-]+)/i);if(m&&!/utf/i.test(m[1])){try{h=new TextDecoder(m[1]).decode(b)}catch(e){}}return h};
const seenL=new Set(),det=new Set(),q=starts.map(s=>new URL(s,location.href).href);let pages=0;
while(q.length&&pages<(max||80)){const u=q.shift();if(seenL.has(u))continue;seenL.add(u);pages++;let h='';try{h=await dec(u)}catch(e){continue}
for(const m of h.matchAll(/href=["']([^"'#]+)["']/g)){let n;try{n=new URL(m[1].replace(/&amp;/g,'&'),u).href}catch(e){continue}if(n.indexOf(location.origin)!==0)continue;if(detRe.test(n))det.add(n);else if(pagRe&&pagRe.test(n)&&!seenL.has(n))q.push(n)}
window._ss='lists '+pages+' det '+det.size;await new Promise(r=>setTimeout(r,500))}
const D=[...det];let i=0;for(const u of D){i++;try{const h=await dec(u);const tx=h.replace(/<script[\s\S]*?<\/script>/g,'').replace(/<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/[０-９]/g,c=>String.fromCharCode(c.charCodeAt(0)-65248)).replace(/\s+/g,' ');
const pm=tx.match(/([\d,]+(?:\.\d+)?)\s*万円/);const p=pm?parseFloat(pm[1].replace(/,/g,'')):0;const ti=(h.match(/<title>([^<]*)/)||['',''])[1].trim().slice(0,40);
const sea=(tx.match(/[^ 。、]{0,18}(海が見|海を望|海を一望|海一望|オーシャン|海水浴|ビーチ|砂浜|海岸|海まで|浜まで|海沿い|海の目の前|目の前が海|海を眺|海眺望|シービュー|海近)[^ 。、]{0,22}/g)||[]);const us=[...new Set(sea)].slice(0,4).join(' ; ');
const kind=/土地のみ|売土地|売地/.test(ti)?'L':'';const st=/商談中|成約済|売約済|ご成約|SOLD/.test(tx)?'NEG?':'';
const rec=[p,ti,u.replace(location.origin,''),st,us].join(' | ');window._sall.push(rec);if(us&&p<=3500)window._sr.push(rec)}catch(e){window._sall.push('ERR '+u)}
window._ss='det '+i+'/'+D.length+' hits '+window._sr.length;await new Promise(r=>setTimeout(r,600))}
window._ss='DONE lists '+pages+' det '+D.length+' hits '+window._sr.length};'scan ready'
