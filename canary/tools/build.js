const {H}=require('./data.js');const fs=require('fs');const {B,G,GS,ISLE,RENT,X}=require('./more.js');
const km=(a,b,c,d)=>{const R=6371,r=x=>x*Math.PI/180,q=Math.sin(r(c-a)/2)**2+Math.cos(r(a))*Math.cos(r(c))*Math.sin(r(d-b)/2)**2;return 2*R*Math.asin(Math.sqrt(q))};
const gr=g=>g?`; Google ${g[0].toFixed(1)} from ${g[1].toLocaleString('en-GB')} reviews`:'; Google rating not confirmed';
const cc=(p,ref)=>Math.round(p+Math.max(p,ref||0)*.065+p*.0107+5000);const REFV={6:573000};
const ISL={GC:'Gran Canaria',TF:'Tenerife',LZ:'Lanzarote',FV:'Fuerteventura'};
const FX=1.07; // US$ per euro, ECB reference rate of 24 Dec 2026 (1.0695)
const eur0=n=>'€'+Math.round(n).toLocaleString('en-GB');
const usd=n=>{const v=n*FX;return v>=10000?'$'+Math.round(v/1000)+'k':'$'+(Math.round(v/10)*10).toLocaleString('en-US')};
const eur=n=>eur0(n)+' ('+usd(n)+')';
// works allowances for houses 8 to 20 (my planning figures, set 28 Dec 2026; 1 to 7 are in data.js)
const W={8:80000,9:40000,10:90000,11:15000,12:15000,13:10000,14:10000,15:20000,16:15000,17:50000,18:40000,19:20000,20:20000};
const EX=fs.existsSync('extra.json')?JSON.parse(fs.readFileSync('extra.json','utf8')):{};
const dollars=t=>t.replace(/€\d[\d,]*\d|€\d/g,(m,o,str)=>{const rest=str.slice(o+m.length);return /^( ?\(\$| to €|[\d,]\d)/.test(rest)?m:m+' ('+usd(+m.slice(1).replace(/,/g,''))+')'});
const PH={1:"https://cdn.thinkwebcontent.com/property/17543/9965530/20261216093530/w1973h1316/s1600x1200/x-297083012.jpg",2:"https://cdn.thinkwebcontent.com/property/5524/10238051/20261125000313/w1000h665/s1600x1200/x-295321118.jpg",3:"https://media.yaencontre.com/img/photo/w630/50399/50399-57923656-1535063260.jpg",4:"https://media.yaencontre.com/img/photo/w630/84050/84050-57247072-1537033140.jpg",5:"https://media.yaencontre.com/img/photo/w630/95058/95058-58084819-1542268364.jpg",6:"https://media.yaencontre.com/img/photo/w630/51004/51004-56088127-1541716559.jpg",7:"https://www.acatifepropiedades.com/_dat/1/32/fotos//223670/2-piscina-tn.jpg",8:"https://cdn.thinkwebcontent.com/property/23503/9961871/20260715211355/w675h900/s1600x1200/x-285461494.jpg",9:"https://img.kyero.com/crop/480x320/properties/21677/21677617/437111063.jpg",10:"https://media.yaencontre.com/img/photo/w630/44213/44213-56708354-1486396288.jpg",11:"https://media.yaencontre.com/img/photo/w630/75740/75740-57443761-1515353381.jpg",12:"https://cdn.thinkwebcontent.com/property/35639/10001026/20260904143330/w1600h1200/s1600x1200/x-288676135.jpg",13:"https://media.yaencontre.com/img/photo/w630/78251/78251-57040240-1498975429.jpg",14:"https://cdn.thinkwebcontent.com/property/28733/10154109/20261125182728/w1600h1200/s1600x1200/x-295411870.jpg",15:"https://cdn.thinkwebcontent.com/property/11203/9191731/20250826124940/w720h540/s1600x1200/x-260835101.jpg",16:"https://img.kyero.com/crop/480x320/properties/20971/20971926/428455221.jpg",17:"https://cdn.thinkwebcontent.com/property/3960/9163370/20250807230149/w2050h1500/s1600x1200/x-259868079.jpg",18:"https://xaehjyex2p.cloudimg.io/https://moonimages.blob.core.windows.net/properties/5110_photos_A5A1qwECwEqxmFZpqPIC8Q.jpg?w=800&h=600",19:"https://cdn.thinkwebcontent.com/property/28540/10012631/20261019173019/w1401h1051/s1600x1200/x-292490460.jpg",20:"https://cdn.thinkwebcontent.com/property/11203/9742959/20260403101712/w1600h1067/s1600x1200/x-277557889.jpg"};
const HN={"Hospital Universitario de Canarias":"Hospital Universitario de Canarias (La Laguna), one of Tenerife's two main public hospitals","Hospital Nuestra Señora de Candelaria":"Hospital Nuestra Señora de Candelaria (Santa Cruz), one of Tenerife's two main public hospitals","Hospital del Sur":"Hospital del Sur (Arona), the smaller public hospital for south Tenerife: confirm which services it has","Hospital Doctor Negrín":"Hospital Doctor Negrín (Las Palmas), one of Gran Canaria's two main public hospitals","Hospital Insular / Materno Infantil":"Hospital Insular and the Materno Infantil children's and maternity hospital (Las Palmas)","Hospital Doctor José Molina Orosa":"Hospital Doctor José Molina Orosa (Arrecife), Lanzarote's main public hospital","Hospital General de Fuerteventura":"Hospital General de Fuerteventura (Puerto del Rosario), the island's general hospital"};
const R=JSON.parse(fs.readFileSync('routes.json','utf8'));const RB=Object.fromEntries(R.map(r=>[r[0],r]));
const SRC=u=>{const h=new URL(u).hostname.replace('www.','');const id=(u.match(/(\d{5,}(?:-\d+)?)/)||[])[1]||'';const n={'thinkspain.com':'thinkSPAIN','yaencontre.com':'yaencontre','kyero.com':'Kyero','acatifepropiedades.com':'Acatife Propiedades','noow.es':'NOOW'}[h]||h;return (n+' '+(h==='noow.es'?'N16-ND-00100':id)).trim()};
const STALE={13:'page copy from 26 Oct 2026'};
const PIN={street:'The map pin is at the street named in the advert, not the exact house.',town:'The map pin is at the village named in the advert, not the exact house.',area:'The map pin is at the district named in the advert, not the exact house.'};
const listings=H.map(h=>{
  const x=X[h.n]||{};const hist=x.price&&x.price!==h.p?h.p:null;if(x.price){h.p=x.price;h.c=cc(h.p,REFV[h.n])}if(x.at){h.y=x.at[0];h.x=x.at[1]}
  const r=RB[h.n]||[h.n,[],[]];const w=x.w||h.w||W[h.n];const all=h.c+w;const I=ISLE[h.i];
  const hosp=r[1].filter(q=>q[2]<=60).map(q=>`${HN[q[0]]}: ${q[3]} km, about ${q[2]} min by car${gr(G[q[0]])}`).join('. ');
  const shops=r[2].length?r[2].map(q=>{const loc=q[1].trim().split(',').slice(-1)[0].trim();const g=GS[q[0]+'|'+loc]||(loc==='Arrecife'&&/Oceano/.test(q[1])?GS['Lidl|Arrecife#Tenorio']:null);return `${q[0]} (${loc}): ${q[3]} km, about ${q[2]} min by car${gr(g)}`}).join('. '):'A Unide supermarket is listed on Avenida de Los Volcanes in Tinajo village (OpenStreetMap); distance not measured; Google rating not confirmed';
  const b=[h.bd+' bedrooms',h.ba+' bathrooms',h.m?h.m+' m² built':'floor area not given',h.pl?'on a '+h.pl.toLocaleString('en-GB')+' m² plot':null,h.yr?'built '+h.yr:'build year not given'].filter(Boolean).join(', ');
  const beach=(x.beach||[]).map(k=>{const q=B[k];const d=km(h.y,h.x,q[1],q[2]);return `${q[0]}: about ${d<10?d.toFixed(1):Math.round(d)} km in a straight line; ${q[3]}`}).join('. ');
  const f={
   'Price / all-in':`**${eur0(h.p)} / ≈${eur0(all)}** = price + ${eur0(h.c-h.p)} for 6.5% transfer tax, lawyer, notary, registry and survey + a ${eur0(w)} works allowance (my figure, not a quote).`+(all>600000?` That is ${eur0(all-600000)} over the €600,000 budget unless the price comes down.`:` ${eur0(600000-all)} would be left under the €600,000 budget.`),
   'Verdict':x.verdict||h.v,
   'Building':b,
   'Pool':x.pool||h.pool,
   'Sea view':x.sea||'Not confirmed.',
   'Beach':beach?beach+'. Straight-line distances from the map pin, which is approximate; the road is longer. No beach is within a 10-minute walk unless it says so here.':'Not confirmed.',
   'Living there':x.living||'Not confirmed.',
   'School':(h.s.startsWith('None')?'No international school could be confirmed on Fuerteventura.':h.s+' by car. Drive times routed without traffic from the map pin.')+' Google shows no star rating for most schools here. School for a child now under one starts at about age 3: ask each school about nursery places and waiting lists.',
   'Hospital':hosp+'. Hospital scores on Google mostly reflect waiting times. Road distances by OpenStreetMap routing from the map pin, no traffic; ratings from Google Maps, 28 Dec 2026.',
   'Shops':shops+'. Road distances by OpenStreetMap routing from the map pin; ratings from Google Maps, 28 Dec 2026.',
   'Dive':h.d+' by car (routed, no traffic).',
   'Water':I.water,
   'Visibility':I.vis,
   'Best dive months':I.months,
   'Dive shops':I.shops,
   'Surf':h.f+' by car (routed, no traffic).',
   'Rental':RENT,
   'Risk':(x.risk||h.k)+' '+PIN[x.at?'street':h.pr]+' Nobody has viewed the house or checked the land registry.',
   'Agent':(x.agent||'See the advert')+(x.agent&&x.agent!=='See the advert'?'. ':': ')+'Advert '+SRC(h.u)
  };
  for(const k in f)f[k]=dollars(f[k]);
  const OLD=JSON.parse(fs.readFileSync('../listings.json','utf8')).listings.find(o=>o.id===String(h.n))||{};
  return {id:String(h.n),title:`${h.t}, ${ISL[h.i]}`,region:ISL[h.i],area:null,area_notes:'',fields:f,links:[{label:SRC(h.u),url:h.u}],
   category:x.cat||null,price_eur:h.p,price_usd_k:Math.round(h.p*FX/1000),...(hist?{price_was_eur:hist}:{}),buy_costs_eur:h.c-h.p,works_eur:w,allin_eur:all,allin_usd_k:Math.round(all*FX/1000),lat:h.y,lng:h.x,status:'for sale (advert checked 28 Dec 2026)',found:'2026-12-26',added:'2026-12-26',checked:'2026-12-28',over_budget:all>600000,status_code:'live',photo:PH[h.n],...(OLD.interesting?{interesting:true}:{}),...(OLD.seen?{seen:true}:{}),...(OLD.deleted?{deleted:OLD.deleted}:{})};
});
fs.writeFileSync('../listings.json',JSON.stringify({updated:'2026-12-28',fx_usd_per_eur:FX,budget_eur_allin:600000,listings},null,1));
console.log(listings.length,listings.map(l=>l.allin_eur).join(' '));
