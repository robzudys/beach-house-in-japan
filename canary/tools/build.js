const {H}=require('./data.js');const fs=require('fs');
const ISL={GC:'Gran Canaria',TF:'Tenerife',LZ:'Lanzarote',FV:'Fuerteventura'};
const eur=n=>'€'+Math.round(n).toLocaleString('en-GB');
const PH={1:"https://cdn.thinkwebcontent.com/property/17543/9965530/20261216093530/w1973h1316/s1600x1200/x-297083012.jpg",2:"https://cdn.thinkwebcontent.com/property/5524/10238051/20261125000313/w1000h665/s1600x1200/x-295321118.jpg",3:"https://media.yaencontre.com/img/photo/w630/50399/50399-57923656-1535063260.jpg",4:"https://media.yaencontre.com/img/photo/w630/84050/84050-57247072-1537033140.jpg",5:"https://media.yaencontre.com/img/photo/w630/95058/95058-58084819-1542268364.jpg",6:"https://media.yaencontre.com/img/photo/w630/51004/51004-56088127-1541716559.jpg",7:"https://www.acatifepropiedades.com/_dat/1/32/fotos//223670/2-piscina-tn.jpg",8:"https://cdn.thinkwebcontent.com/property/23503/9961871/20260715211355/w675h900/s1600x1200/x-285461494.jpg",9:"https://img.kyero.com/crop/480x320/properties/21677/21677617/437111063.jpg",10:"https://media.yaencontre.com/img/photo/w630/44213/44213-56708354-1486396288.jpg",11:"https://media.yaencontre.com/img/photo/w630/75740/75740-57443761-1515353381.jpg",12:"https://cdn.thinkwebcontent.com/property/35639/10001026/20260904143330/w1600h1200/s1600x1200/x-288676135.jpg",13:"https://media.yaencontre.com/img/photo/w630/78251/78251-57040240-1498975429.jpg",14:"https://cdn.thinkwebcontent.com/property/28733/10154109/20261125182728/w1600h1200/s1600x1200/x-295411870.jpg",15:"https://cdn.thinkwebcontent.com/property/11203/9191731/20250826124940/w720h540/s1600x1200/x-260835101.jpg",16:"https://img.kyero.com/crop/480x320/properties/20971/20971926/428455221.jpg",17:"https://cdn.thinkwebcontent.com/property/3960/9163370/20250807230149/w2050h1500/s1600x1200/x-259868079.jpg",18:"https://xaehjyex2p.cloudimg.io/https://moonimages.blob.core.windows.net/properties/5110_photos_A5A1qwECwEqxmFZpqPIC8Q.jpg?w=800&h=600",19:"https://cdn.thinkwebcontent.com/property/28540/10012631/20261019173019/w1401h1051/s1600x1200/x-292490460.jpg",20:"https://cdn.thinkwebcontent.com/property/11203/9742959/20260403101712/w1600h1067/s1600x1200/x-277557889.jpg"};
const HN={"Hospital Universitario de Canarias":"Hospital Universitario de Canarias (La Laguna), one of Tenerife's two main public hospitals","Hospital Nuestra Señora de Candelaria":"Hospital Nuestra Señora de Candelaria (Santa Cruz), one of Tenerife's two main public hospitals","Hospital del Sur":"Hospital del Sur (Arona), the smaller public hospital for south Tenerife: confirm which services it has","Hospital Doctor Negrín":"Hospital Doctor Negrín (Las Palmas), one of Gran Canaria's two main public hospitals","Hospital Insular / Materno Infantil":"Hospital Insular and the Materno Infantil children's and maternity hospital (Las Palmas)","Hospital Doctor José Molina Orosa":"Hospital Doctor José Molina Orosa (Arrecife), Lanzarote's main public hospital","Hospital General de Fuerteventura":"Hospital General de Fuerteventura (Puerto del Rosario), the island's general hospital"};
const R=JSON.parse(fs.readFileSync('routes.json','utf8'));const RB=Object.fromEntries(R.map(r=>[r[0],r]));
const SRC=u=>{const h=new URL(u).hostname.replace('www.','');const id=(u.match(/(\d{5,}(?:-\d+)?)/)||[])[1]||'';const n={'thinkspain.com':'thinkSPAIN','yaencontre.com':'yaencontre','kyero.com':'Kyero','acatifepropiedades.com':'Acatife Propiedades','noow.es':'NOOW'}[h]||h;return (n+' '+(h==='noow.es'?'N16-ND-00100':id)).trim()};
const STALE={13:'page copy from 26 Oct 2026'};
const PIN={street:'The map pin is at the street named in the advert, not the exact house.',town:'The map pin is at the village named in the advert, not the exact house.',area:'The map pin is at the district named in the advert, not the exact house.'};
const listings=H.map(h=>{
  const r=RB[h.n]||[h.n,[],[]];const left=600000-h.c;
  const hosp=r[1].filter(x=>x[2]<=60).map(x=>`${HN[x[0]]}: ${x[3]} km, about ${x[2]} min by car`).join('. ');
  const shops=r[2].length?r[2].map(x=>`${x[0]} (${x[1].trim().split(',').slice(-1)[0].trim()}): ${x[3]} km, about ${x[2]} min by car`).join('. '):'A Unide supermarket is listed on Avenida de Los Volcanes in Tinajo village (OpenStreetMap); distance not measured';
  const b=[h.bd+' bedrooms',h.ba+' bathrooms',h.m?h.m+' m² built':'floor area not given',h.pl?'on a '+h.pl.toLocaleString('en-GB')+' m² plot':null,h.yr?'built '+h.yr:'build year not given'].filter(Boolean).join(', ');
  const f={
   'Price / all-in':`**${eur(h.p)} / ≈${eur(h.c)}** with 6.5% transfer tax, about 1.07% lawyer and €5,000 notary, registry and survey. `+(h.w?`With a ${eur(h.w)} works allowance (my estimate, not a quote): **≈${eur(h.c+h.w)}**.`:`${eur(left)} is left under the €600,000 budget for works.`),
   'Verdict':h.v,
   'Building':b,
   'Pool':h.pool,
   'School':h.s+' by car'+(h.s.startsWith('None')?'':'')+'. Drive times routed without traffic from the map pin.',
   'Hospital':hosp+'. Road distances by OpenStreetMap routing from the map pin, no traffic, 26 Dec 2026.',
   'Shops':shops+'. OpenStreetMap, 26 Dec 2026.',
   'Dive':h.d,
   'Surf':h.f,
   'Risk':h.k+' '+PIN[h.pr]+' Nobody has viewed the house or checked the land registry.',
   'Agent':'See the advert: '+SRC(h.u)
  };
  if(h.s.startsWith('None'))f.School='No international school could be confirmed on Fuerteventura.';
  return {id:String(h.n),title:`${h.t}, ${ISL[h.i]}`,region:ISL[h.i],area:null,area_notes:'',fields:f,links:[{label:SRC(h.u),url:h.u}],
   price_eur:h.p,allin_eur:h.c,works_eur:h.w||null,lat:h.y,lng:h.x,status:`listed (${STALE[h.n]||'checked 26 Dec 2026'})`,found:'2026-12-26',added:'2026-12-26',over_budget:h.c>600000,status_code:'live',photo:PH[h.n]};
});
fs.writeFileSync('listings.json',JSON.stringify({updated:'2026-12-26',budget_eur_allin:600000,listings},null,1));
console.log(listings.length,listings.map(l=>l.allin_eur).join(' '));
