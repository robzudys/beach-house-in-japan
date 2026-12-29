"""Makes canary/index.html from the Japan map's index.html (one folder up), so the two pages stay the same site.

  python3 canary/tools/port.py        run from the repository root after the Japan page changes

Every replacement must match exactly once; if the Japan page changed in that spot the script stops and names it.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, '..', '..', 'index.html'); out = os.path.join(HERE, '..', 'index.html')
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit(f'port.py: expected {n} match(es), found {s.count(a)}: {a[:90]!r}')
    s = s.replace(a, b)


def cut(a, b, new):
    """replace everything from marker a up to (not including) marker b"""
    global s
    if s.count(a) != 1 or s.count(b) < 1: sys.exit(f'port.py: marker missing: {a[:60]!r} / {b[:60]!r}')
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]


rep('<title>Japan beach house map</title>', '<title>Canary Islands house map</title>')
rep('<h1>Japan surf and dive houses</h1>', '<h1>Canary Islands family houses</h1>')
rep('<script src="config.js"></script>', '<script src="../config.js"></script>')
cut('<select id="cat" aria-label="Category">', '<select id="region"', '<select id="cat" aria-label="Budget"><option value="">All houses</option><option value="b1">All-in under €550k</option><option value="b2">All-in €550k to €600k</option><option value="b3">All-in over €600k</option></select>\n      <select id="sea" aria-label="Sea"><option value="">Sea: any</option><option value="beachfront">Beachfront</option><option value="seaview">Sea view, open</option><option value="seaview_partial">Sea view, partial</option><option value="beachwalk">Beach on foot</option><option value="anysea">Any of these</option></select>\n      ')
rep('<option value="">All regions</option><option>Okinawa</option><option>Kyushu</option><option>Mainland</option><option>Hokkaido</option>', '<option value="">All islands</option><option>Gran Canaria</option><option>Tenerife</option><option>Lanzarote</option><option>Fuerteventura</option>')
rep('aria-label="Region"', 'aria-label="Island"')
cut('<p class="note">', '</p>', '<p class="note">Pins sit at the street, village or district named on the listing, not the exact house: portals don\'t publish street addresses. All-in = price + 6.5% transfer tax + lawyer, notary, registry and survey + my works allowance. US dollars are shown in brackets at <span id="fxnote">$1.07</span> per euro. Budget is €600,000 all-in.')
cut('<details id="haz" hidden>', '</details>', '''<details id="haz" hidden><summary>Sea, fire and land hazards</summary><div class="in"><div id="hazlist"></div><div id="hazkey"></div>
      <p class="small">No colour does not mean safe: some areas are not mapped, and our pins are approximate. Sources: flood zones from the <a href="https://www.miteco.gob.es/es/agua/temas/gestion-de-los-riesgos-de-inundacion/snczi.html" target="_blank" rel="noopener">national flood zone map</a>; fire zones and risk classes from the Canary government (<a href="https://www.idecanarias.es/listado_servicios/riesgomap-mapas-riesgo-total" target="_blank" rel="noopener">RiesgoMap 2014</a>, IDECanarias).</p></div>''')

# pin colours: by all-in cost against the budget
cut('const GROUPS=[', 'let leg=', '''const GROUPS=[
  ['b1','#11875d','All-in under €550k'],
  ['b2','#c27a00','All-in €550k to €600k'],
  ['b3','#5b5f97','All-in over €600k: only if the price comes down']];
const GC=Object.fromEntries(GROUPS.map(g=>[g[0],g]));
const group=d=>d.status_code==='gone'?'gone':d.allin_eur<550000?'b1':d.allin_eur<=600000?'b2':'b3';
const colour=d=>(GC[group(d)]||[0,'#666'])[1];
const glyphColour=d=>'#fff';
// what the listing photos show about the sea (checked photo by photo)
const SEA={beachfront:['#d62828','Beachfront'],seaview:['#0077b6','Sea view, open'],seaview_partial:['#ffe100','Sea view, partial'],beachwalk:['#ec4899','Beach on foot']};
const fx=()=>(metaInfo&&metaInfo.fx_usd_per_eur)||1.07;
const eur0=n=>'€'+Math.round(n).toLocaleString('en-GB');
const usd=n=>{const v=n*fx();return v>=10000?'$'+Math.round(v/1000)+'k':'$'+(Math.round(v/10)*10).toLocaleString('en-US')};
const eur=n=>`${eur0(n)} (${usd(n)})`;
''')
rep("const SHOW=['Building','Beach','Sea view',", "const SHOW=['Verdict','Building','Pool','Beach','Sea view',")
rep("'Hospital','Shops','Surf',", "'Hospital','Shops','Crime','Surf',")
for k in ['deleted', 'interesting', 'seen', 'progress', 'compare']: rep('bhj_' + k, 'chm_' + k)
rep(' (Rob, 23 Dec 2026)', '')
rep('>Japan basics</a>', '>Canary basics</a>')

# checklist, money helpers and the blocks on the card
cut('const CHECKS={', 'function progBlock(d){', '''const CHECKS={
  land:['Registered title matches the house','Is the property in the Land Registry in the name of the seller, free of charges? Do the registry, the cadastre and the real built area match?','¿Está la finca inscrita en el Registro de la Propiedad a nombre del vendedor y libre de cargas? ¿Coinciden el Registro, el Catastro y la superficie construida real?'],
  licence:['House, extensions and pool are licensed','Do the house, every extension and the pool have a building licence and a first-occupation licence or habitability certificate?','¿Tienen la vivienda, las ampliaciones y la piscina licencia de obra y licencia de primera ocupación o cédula de habitabilidad?'],
  zone:['Land is urban, not rustic','Is the plot classed as urban land? If it is rustic or protected land, which category, and is the house legal there?','¿El suelo está clasificado como urbano? Si es rústico o protegido, ¿de qué categoría, y cuál es la situación legal de la vivienda?'],
  struct:['Structure, wiring and damp are sound','In which year was the house built and last rewired? Is there a structural report, and any history of damp or of aluminous cement?','¿En qué año se construyó la casa y se renovó la instalación eléctrica? ¿Hay informe estructural, humedades o cemento aluminoso?'],
  util:['Mains water, sewer and power','Is the water mains or delivered, and how big is the cistern? Is there a public sewer or a septic tank? What power is contracted?','¿El agua es de red o de cuba, y qué capacidad tiene el aljibe? ¿Hay alcantarillado o fosa séptica? ¿Qué potencia eléctrica está contratada?'],
  pool:['Pool is private, legal and working','Is the pool private to this house, is it licensed, and does it work without leaks? When was it last refurbished?','¿La piscina es privada de esta vivienda, tiene licencia y funciona sin fugas? ¿Cuándo se reformó por última vez?'],
  debts:['No debts, tenants or tourist licence problems','Is the house sold empty, with property tax and community fees paid? Is there a holiday-let licence, and does it pass to the buyer?','¿Se vende libre de inquilinos y al corriente de IBI y comunidad? ¿Tiene licencia de vivienda vacacional, y se transmite al comprador?'],
  ref:['Tax reference value is not above the price','What is the official reference value (valor de referencia de Catastro) of the property?','¿Cuál es el valor de referencia de Catastro del inmueble?'],
  buyer:['You are allowed to buy','For the lawyer, not the agent: is any rule in force that limits purchases by people without long residence in the Canary Islands?','Para el abogado: ¿hay en vigor alguna norma que limite la compra a quienes no llevan años de residencia en Canarias?']};
const ST={C:'Confirmed',P:'Problem',A:'Ask'};
const mrange=a=>`${eur0(a[0])} to ${eur0(a[1])} (${usd(a[0])} to ${usd(a[1])})`;
const yk=v=>eur(v);
const yrange=a=>a[0]===a[1]?eur(a[0]):mrange(a);
const CAR={need:'You need a car.',ok:'You can manage without a car at times, but one helps.',no:'You can live here without a car.'};
const days=s=>/^\\d{4}-\\d\\d-\\d\\d$/.test(s||'')?Math.max(0,Math.floor(daysAgo(s))):null;
const RISK={'Muy bajo':'very low','Bajo':'low','Medio':'medium','Alto':'high','Muy alto':'very high'}; // classes as stored by tools/hazard.js
const RORD=['Muy bajo','Bajo','Medio','Alto','Muy alto'];
function hazText(h){
  if(!h)return null;
  const zone=(n,o)=>!o?`${n}: not looked up`:o.t100.pin?`<b>${n}: the pin is inside the 100-year flood zone</b>`:o.t500.pin?`<b>${n}: the pin is inside the 500-year flood zone</b>`:o.t500.near||o.t100.near?`<b>${n}: a mapped flood zone lies within 200 m</b>, none at the pin`:`${n}: nothing mapped within 200 m`;
  const cls=(n,o)=>{if(!o)return `${n}: not looked up`;const worst=[o.pin,...(o.near||[])].filter(Boolean).sort((a,b)=>RORD.indexOf(b)-RORD.indexOf(a))[0];
    if(!o.pin&&!worst)return `${n}: not classed here`;
    const t=o.pin?`${RISK[o.pin]||esc(o.pin)} at the pin`:'not classed at the pin';const more=worst&&worst!==o.pin?`, ${RISK[worst]||esc(worst)} within 200 m`:'';
    return RORD.indexOf(worst)>=3?`<b>${n}: ${t}${more}</b>`:`${n}: ${t}${more}`};
  const out=[zone('Sea flooding',h.seaflood),zone('River and ravine flooding',h.riverflood),
    !h.zari?'Wildfire zone: not looked up':h.zari.pin?'<b>Wildfire: the pin is inside an official high-risk zone</b>':h.zari.near?'<b>Wildfire: an official high-risk zone lies within 200 m</b>':'Wildfire: no official high-risk zone within 200 m',
    cls('Wildfire risk',h.fire),cls('Volcanic risk',h.volcano),cls('Landslide and rockfall risk',h.slope)];
  if(h.elev!=null)out.push(`Ground height at the pin: about ${h.elev} m`);
  return out;
}
''')
rep("<option value=\"\">My progress: none</option>", "<option value=\"\">My progress: none</option>")
cut("  const money=`<div class=\"blk\"><h3>What it costs</h3><table>", "  const haz=", """  const money=`<div class="blk"><h3>What it costs</h3><table>
   ${row('Price',eur(d.price_eur))}${row('Cost to buy',mrange(c.buy))}${row('Works to make it right',mrange(c.fix))}
   ${row('All-in',mrange(c.total),1)}
   ${row('Every year after that',yrange(c.year),1)}</table>
   ${c.total[1]>600000?`<p><b>${c.total[0]>600000?'Over':'The high end is over'} the ${eur(600000)} budget.</b> It only fits if the price comes down.</p>`:''}
   ${c.estate?'<p><b>Plus a community or urbanisation fee.</b> The amount is not known: ask.</p>':''}
   <details><summary>What is in the yearly cost</summary><table>${c.rows.map(r=>row(esc(r[0]),yrange([r[1],r[2]]))).join('')}</table></details>
   <p class="small">These are my estimates, not quotes. Mortgage costs, furniture and moving are not included.</p></div>`;
""")
rep("<h3>Sea and land hazards</h3>${h?`<p>${h.join('<br>')}</p><p class=\"small\">First check only: the pin is approximate. Check the exact address before an offer.</p>`", "<h3>Sea, fire and land hazards</h3>${h?`<p>${h.join('<br>')}</p><p class=\"small\">First check only: the pin is approximate, and the risk classes come from a 2014 regional map. Check the exact address before an offer.</p>`")
rep("Copy the open questions (Japanese and English)", "Copy the open questions (Spanish and English)")
cut("  const hist=p.history,ch=", "  const dd=days(d.found),pm=p.ppm;", "  const hist=p.history,ch=hist.length>1?`Price history: ${hist.map(x=>`${eur(x[1])}${/^\\d/.test(x[0])?' ('+esc(foundText({found:x[0]}).replace('Found ',''))+')':' (earlier)'}`).join(', then ')}.`:'No price change seen since we found it.';\n")
rep("""<p class="small">These are asking prices. Look up real sales nearby in the <a href="https://www.reinfolib.mlit.go.jp/" target="_blank" rel="noopener">government property library</a>.</p></div>`;""", """<p class="small">These are asking prices. Look up real sale prices for the town in the <a href="https://penotariado.com/inmobiliario/" target="_blank" rel="noopener">notaries' property statistics</a>.</p></div>`;""")
cut("  const aw=`<div class=\"blk\"><h3>When you are away</h3>", "  return money+haz+chk+price+drive+aw;", """  const aw=`<div class="blk"><h3>Living here all year</h3><p>${esc(p.climate.weather)}</p><p><b>Wind, dust and storms:</b> ${esc(p.climate.storm)}<br><b>Salt exposure:</b> ${esc(p.climate.salt)}</p></div>`;
""")
rep("['Price',d=>`¥${d.price_yen_m}M ($${d.price_usd_k}k)`],", "['Price',d=>eur(d.price_eur)],")
rep("['Per year',d=>P(d,p=>yrange(p.cost.year)+(p.cost.estate?' plus estate fee':''))],", "['Per year',d=>P(d,p=>yrange(p.cost.year)+(p.cost.estate?' plus community fee':''))],\n   ['Pool',d=>md((d.fields||{}).Pool||'')],\n   ['School',d=>md((d.fields||{}).School||'')],")
import re as _re
s, _n = _re.subn(r"' of \d+ points'\)", "' of '+Object.keys(CHECKS).length+' points')", s)
assert _n == 1, 'points count text not found'

# hazard layers: Spanish and Canary WMS services instead of the Japanese tiles
cut("const HB='https://disaportaldata.gsi.go.jp/raster/';", "document.getElementById('cardbody').addEventListener('change'", """const IDEE='https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones',RMAP='https://idecan1.grafcan.es/ServicioWMS/RIESGOMAP',ZARI='https://idecan2.grafcan.es/ServicioWMS/ZARI';
const HAZ=[['sea','Sea flooding, 500-year zone',[[IDEE,'NZ.Flood.MarinaT500']]],['river','River and ravine flooding, 500-year zone',[[IDEE,'NZ.Flood.FluvialT500']]],
  ['zari','Official high wildfire-risk zones',[[ZARI,'ZARI']]],['fire','Wildfire risk class',[[RMAP,'RT_INCENDIO_FORESTAL']]],['volcano','Volcanic risk class',[[RMAP,'RT_VOLCANICO']]],
  ['slope','Landslide and rockfall risk class',[[RMAP,'RT_DINAMICA_LADERAS']]]];
const hazOn=new Set(),hazLay={};
function initHaz(){
  const M=20037508.342789244;
  for(const [k,,sets] of HAZ)hazLay[k]=sets.map(([base,layer])=>new google.maps.ImageMapType({name:layer,tileSize:new google.maps.Size(256,256),minZoom:2,maxZoom:19,opacity:.6,
    getTileUrl:(c,z)=>{const n=1<<z;if(c.y<0||c.y>=n||z<8)return null;const x=((c.x%n)+n)%n,w=2*M/n,x0=-M+x*w,y1=M-c.y*w;
      return `${base}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=${layer}&STYLES=&SRS=EPSG:3857&BBOX=${x0},${y1-w},${x0+w},${y1}&WIDTH=256&HEIGHT=256&FORMAT=image/png&TRANSPARENT=TRUE`}}));
  document.getElementById('hazlist').innerHTML=HAZ.map(h=>`<label><input type="checkbox" data-h="${h[0]}">${h[1]}</label>`).join('');
  document.getElementById('haz').hidden=false;
}
document.getElementById('hazlist').addEventListener('change',e=>{
  const k=e.target.dataset.h;if(!k)return;
  e.target.checked?hazOn.add(k):hazOn.delete(k);
  map.overlayMapTypes.clear();for(const h of HAZ)if(hazOn.has(h[0]))hazLay[h[0]].forEach(l=>map.overlayMapTypes.push(l));
  const cls=['fire','volcano','slope'].some(x=>hazOn.has(x));
  document.getElementById('hazkey').innerHTML=(cls?`<div class="key">${RKEY.map(x=>`<i style="background:${x[0]}"></i><span>${x[1]}</span>`).join('')}</div><p class="small">Risk classes are from the Canary government's 2014 RiesgoMap and mix the hazard with what stands in its way.</p>`:'')+(hazOn.size?'<p class="small">Zoom in to an island to see the layers.</p>':'');
});
""")
rep("const hazOn=new Set(),hazLay={};\nfunction initHaz(){\n  const M=", "const RKEY=__RKEY__;\nconst hazOn=new Set(),hazLay={};\nfunction initHaz(){\n  const M=")

# card, list, filters and map
rep("<div class=\"big\"><b>Price ¥${d.price_yen_m}M ($${d.price_usd_k}k)</b> · <b>All-in ≈¥${d.allin_yen_m}M ($${d.allin_usd_k}k)</b></div>", "<div class=\"big\"><b>Price ${eur(d.price_eur)}</b> · <b>All-in ≈${eur(d.allin_eur)}</b></div>")
rep("const cat=`<div class=\"catline\"><i class=\"dot\" style=\"background:${g?g[1]:'#666'}\"></i><b>${esc(g?g[2]:'Sold or removed')}</b></div>`;", "const sv=SEA[d.category];\n  const cat=`<div class=\"catline\"><i class=\"dot\" style=\"background:${g?g[1]:'#666'}\"></i><b>${esc(g?g[2]:'Sold or removed')}</b>${sv?` · <i class=\"dot\" style=\"background:${sv[0]}\"></i><b>${sv[1]}</b>`:''}</div>`;")
rep("const c=document.getElementById('cat').value,r=document.getElementById('region').value,", "const c=document.getElementById('cat').value,sea=document.getElementById('sea').value,r=document.getElementById('region').value,")
rep("(!c||(d.category||'surfdive')===c)", "(!c||group(d)===c)&&(!sea||(sea==='anysea'?!!SEA[d.category]:d.category===sea))")
rep("if(s==='allin')v=[...v].sort((a,b)=>a.allin_usd_k-b.allin_usd_k);", "if(s==='allin')v=[...v].sort((a,b)=>a.allin_eur-b.allin_eur);")
rep("¥${d.price_yen_m}M ($${d.price_usd_k}k)</span><span>all-in ≈¥${d.allin_yen_m}M ($${d.allin_usd_k}k)</span>", "${eur(d.price_eur)}</span><span>all-in ≈${eur(d.allin_eur)}</span>")
rep("${GC[d.category]?`<i class=\"dot\" style=\"background:${GC[d.category][1]}\"></i><b>${esc(GC[d.category][2])}</b> · `:''}${esc(d.region)}", "${SEA[d.category]?`<i class=\"dot\" style=\"background:${SEA[d.category][0]}\"></i><b>${SEA[d.category][1]}</b> · `:''}${esc(d.region)}")
rep("· last checked ${metaInfo.updated} · ¥${metaInfo.fx_yen_per_usd} per US$`", "· last checked ${metaInfo.updated} · budget ${eur(metaInfo.budget_eur_allin)} all-in`;document.getElementById('fxnote').textContent='$'+fx()")
rep("These are removed from the shared map at the next daily update. Until then you can restore them here.", "These are removed from the shared map at the next daily update. Until then you can restore them here.")
rep("document.getElementById('cat').value='';document.getElementById('region').value='';", "document.getElementById('cat').value='';document.getElementById('sea').value='';document.getElementById('region').value='';")
rep("['cat','region','sort','hidegone','intnew','pfilter']", "['cat','sea','region','sort','hidegone','intnew','pfilter']")
rep("center:{lat:31.5,lng:132},zoom:5", "center:{lat:28.45,lng:-15.2},zoom:8")
rep("title:`${d.id}. ${d.title} – ¥${d.price_yen_m}M ($${d.price_usd_k}k) / all-in ¥${d.allin_yen_m}M ($${d.allin_usd_k}k)`", "title:`${d.id}. ${d.title} – ${eur(d.price_eur)} / all-in ${eur(d.allin_eur)}`")
s = s.replace('__RKEY__', "[['#4c7300','Very low'],['#98e600','Low'],['#ffff00','Medium'],['#ffaa00','High'],['#ff0000','Very high']]")
left = [m for m in re.finditer(r'yen|usd_k|¥|Japan(?!ese and)|gsi\.go|k\$|u\$|y\$|yk0', s)]
for m in left: print('LEFT:', s[max(0, m.start() - 70):m.end() + 50].replace('\n', ' '))
open(out, 'w', encoding='utf-8').write(s)
print('wrote', os.path.relpath(out))
