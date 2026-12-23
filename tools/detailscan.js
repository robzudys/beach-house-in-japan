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
;window._auto=async(max,starts,skipRe)=>{window._sr=[];window._sall=[];window._ss='run';window._err=[];
const dec=async u=>{const r=await fetch(u);if(!r.ok){window._err.push(r.status+' '+u);return ''}const ct=r.headers.get('content-type')||'';if(ct&&!/html/i.test(ct))return '';const b=await r.arrayBuffer();let h=new TextDecoder('utf-8').decode(b);const m=h.slice(0,3000).match(/charset=["']?([\w-]+)/i);if(m&&!/utf/i.test(m[1])){try{h=new TextDecoder(m[1]).decode(b)}catch(e){}}return h};
const seen=new Set(),q=(starts||['/']).map(s=>new URL(s,location.href).href);let n=0,det=0;const keys=new Set();
while(q.length&&n<(max||150)){const u=q.shift();if(seen.has(u))continue;seen.add(u);n++;let h='';try{h=await dec(u)}catch(e){window._err.push('ERR '+u);continue}if(!h)continue;
for(const m of h.matchAll(/href=["']([^"'#]+)["']/g)){let x;try{x=new URL(m[1].replace(/&amp;/g,'&'),u)}catch(e){continue}if(x.origin!==location.origin)continue;const s=x.href;if(/\.(jpe?g|png|gif|pdf|css|js|ico|zip|xml|webp|svg)(\?|$)/i.test(s))continue;if(/contact|inquiry|toiawase|login|cart|mailto|wp-json|feed|rent|chintai|賃貸/i.test(s))continue;if(skipRe&&skipRe.test(s))continue;if(!seen.has(s)&&q.length<3000)q.push(s)}
const tx=h.replace(/<script[\s\S]*?<\/script>/g,'').replace(/<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/[０-９]/g,c=>String.fromCharCode(c.charCodeAt(0)-65248)).replace(/\s+/g,' ');
const prices=tx.match(/[\d,]+(?:\.\d+)?\s*万円/g)||[];const isDet=prices.length>0&&prices.length<=6&&/(所在地|住所|物件所在)/.test(tx)&&/(建物|間取|築年|構造)/.test(tx);
if(isDet){det++;const p=parseFloat(prices[0].replace(/[,万円\s]/g,''));const ti=(h.match(/<title>([^<]*)/)||['',''])[1].trim().slice(0,36);const sea=[...new Set(tx.match(/[^ 。、]{0,16}(海が見|海を望|海を一望|海一望|オーシャン|海水浴|ビーチ|砂浜|海岸|海まで|浜まで|海沿い|海の目の前|目の前が海|海を眺|海眺望|シービュー|海近|海側)[^ 。、]{0,20}/g)||[])].slice(0,4).join(' ; ');const st=/商談中|成約済|売約済|ご成約|SOLD/.test(tx)?'NEG?':'';const k=p+ti;if(!keys.has(k)){keys.add(k);const rec=[p,ti,u.replace(location.origin,''),st,sea].join(' | ');window._sall.push(rec);if(sea&&p<=3500)window._sr.push(rec)}}
window._ss='pages '+n+' queue '+q.length+' det '+det+' hits '+window._sr.length;await new Promise(r=>setTimeout(r,450))}
window._ss='DONE pages '+n+' left '+q.length+' det '+det+' hits '+window._sr.length+' err '+window._err.length};'scan ready'
