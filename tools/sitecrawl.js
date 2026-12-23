// Same-origin crawler for small estate-agent sites. Run in the page:
//   eval(await (await fetch('https://robzudys.github.io/beach-house-in-japan/tools/sitecrawl.js')).text())
// Options before running: window._max (pages, default 45), window._only (RegExp a followed link must match).
// Result: window._c (status), window._L (one line per house: price in man-yen, [NEW] if not in the
// previous run's baseline kept in localStorage.jbase, text, link tail). Houses <= 3300 man-yen with sea words only.
window._c='run';window._ch={};(async()=>{try{
const q=[location.href],vis=new Set(),MAX=window._max||45;
const good=/(bukken|buy|sale|baibai|list|search|kodate|house|property|estate|archives|category|page|paged|[?&]p=|select|water|coat|mode|sell|used|chuko|villa|besso|result|fudo|item|ocean|sea)/i;
const bad=/(rent|chintai|contact|inquiry|company|blog|news|\.pdf|\.jpg|\.png|mailto|tel:|javascript|login|privacy|staff|voice|column|facebook|instagram|twitter|line\.me|hstb|favorite|print)/i;
const sea=/海|ビーチ|オーシャン|砂浜|眺望/;let n=0;
while(q.length&&n<MAX){const url=q.shift();if(vis.has(url))continue;vis.add(url);let doc;
 try{const r=await fetch(url);const b=await r.arrayBuffer();let h=new TextDecoder('utf-8').decode(b);
  const cs=(h.slice(0,2000).match(/charset=["']?([\w-]+)/i)||[])[1]||'';
  if(/shift|sjis/i.test(cs))h=new TextDecoder('shift_jis').decode(b);else if(/euc/i.test(cs))h=new TextDecoder('euc-jp').decode(b);
  doc=new DOMParser().parseFromString(h,'text/html')}catch(e){continue}
 n++;
 for(const a of doc.querySelectorAll('a[href]')){let h;try{h=new URL(a.getAttribute('href'),url).href.split('#')[0]}catch(e){continue}
  if(new URL(h).host!==location.host||/\.(jpe?g|png|gif|webp|pdf)(\?|$)/i.test(h))continue;const tx=a.textContent.trim();
  let box=a;for(let i=0;i<6&&box.parentElement;i++){if(/万円/.test(box.textContent)&&box.textContent.length>40)break;box=box.parentElement}
  const t=box.textContent.replace(/\s+/g,' ').replace(/[０-９]/g,c=>String.fromCharCode(c.charCodeAt(0)-65248)).replace(/，/g,',').trim();const card=t.length<900&&/万円/.test(t);
  if(card){const pm=t.match(/([\d,]+(?:\.\d+)?)\s*万円/);const oku=/億/.test(t.slice(0,t.indexOf('万円')).slice(-12));const p=pm?+pm[1].replace(/,/g,''):0;
   if(p&&p<=3300&&!oku&&sea.test(t)&&!/売地|売土地|土地\s|売・土地|マンション|賃貸|貸家/.test(t.slice(0,90))){const k=p+'|'+t.slice(0,60);if(!window._ch[k])window._ch[k]={p,t:t.slice(0,170),h}}}
  const pager=/^\d+$|^次|^>|^›|^»|next/i.test(tx)||/[?&/](page|paged|pg|p)[=/]\d+/i.test(h);
  if(!vis.has(h)&&!q.includes(h)&&!bad.test(h)&&(!window._only||window._only.test(h))&&!/賃貸|貸/.test(tx)){
   if(pager)q.unshift(h);else if(!card&&(good.test(h.replace(location.origin,''))||/売|物件|戸建|住宅|別荘|一覧|海/.test(tx)))q.push(h)}}
 window._c='run '+n+' q'+q.length+' hits'+Object.keys(window._ch).length;await new Promise(r=>setTimeout(r,1100))}
let prev={};try{prev=JSON.parse(localStorage.jbase||'{}')}catch(e){}
const now={};for(const k in window._ch)now[k]=window._ch[k].p;try{localStorage.jbase=JSON.stringify(now)}catch(e){}
const np=Object.keys(prev).length;
window._L=Object.entries(window._ch).sort((a,b)=>a[1].p-b[1].p).map(([k,x])=>x.p+(np&&prev[k]===undefined?'[NEW]':'')+(np&&prev[k]!==undefined&&prev[k]!==x.p?'[WAS'+prev[k]+']':'')+' '+x.t.slice(0,80)+' ~'+x.h.slice(-14)).join(' | ').replace(/[=?&]/g,'~');
window._gone=Object.keys(prev).filter(k=>!(k in now)).length;
window._c='done pages'+n+' left'+q.length+' hits'+Object.keys(window._ch).length+' prev'+np+' gone'+window._gone+' len'+window._L.length}catch(e){window._c='err '+e}})();
