// Hazard lookup for the Canary map. It must run in a browser page, because the map services only answer browsers:
// open the live map (https://robzudys.github.io/beach-house-in-japan/canary/), run this whole file as in-page JavaScript,
// wait until window.HZD === 1, then save JSON.stringify(window.HZOUT) into tools/data/hazard.json (merge with what is there)
// and run tools/enrich.py. Set window.HZIDS = ['21','22'] first to look up only those houses.
// Sources: national flood zone map (servicios.idee.es), RiesgoMap 2014 and ZARI fire zones (IDECanarias), Open-Meteo elevation.
window.HZOUT = {}; window.HZD = 0; window.HZE = [];
(async () => {
  const j = await fetch('listings.json', {cache: 'no-store'}).then(r => r.json());
  const want = window.HZIDS, L = j.listings.filter(d => d.status_code === 'live' && !d.deleted && (!want || want.includes(d.id)));
  const R = 'https://idecan1.grafcan.es/ServicioWMS/RIESGOMAP', Z = 'https://idecan2.grafcan.es/ServicioWMS/ZARI', I = 'https://servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones';
  const RL = {volcano: 'RT_VOLCANICO', fire: 'RT_INCENDIO_FORESTAL', slope: 'RT_DINAMICA_LADERAS'};
  const N = 41, HALF = 200;   // a 400 m box around the pin, about 10 m per pixel; "near" = within 200 m
  const box = (lat, lng) => { const dy = HALF / 111320, dx = HALF / (111320 * Math.cos(lat * Math.PI / 180)); return [lng - dx, lat - dy, lng + dx, lat + dy] };
  const img = async (base, layer, b) => {
    const u = `${base}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=${layer}&STYLES=&SRS=EPSG:4326&BBOX=${b.join(',')}&WIDTH=${N}&HEIGHT=${N}&FORMAT=image/png&TRANSPARENT=TRUE`;
    const bm = await createImageBitmap(await (await fetch(u)).blob()); const c = new OffscreenCanvas(N, N); const x = c.getContext('2d'); x.drawImage(bm, 0, 0); return x.getImageData(0, 0, N, N).data };
  const gfi = async (base, layer, b, X, Y) => (await fetch(`${base}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&LAYERS=${layer}&QUERY_LAYERS=${layer}&STYLES=&SRS=EPSG:4326&BBOX=${b.join(',')}&WIDTH=${N}&HEIGHT=${N}&X=${X}&Y=${Y}&INFO_FORMAT=text/plain&FEATURE_COUNT=3`).then(r => r.text())).replace(/\s+/g, ' ');
  const norm = s => s ? s[0].toUpperCase() + s.slice(1).toLowerCase() : s;   // "Muy Bajo" -> "Muy bajo"
  const col = {}, c = N >> 1, inside = (x, y) => (x - c) ** 2 + (y - c) ** 2 <= c * c;
  let elev = [];
  try { elev = (await fetch(`https://api.open-meteo.com/v1/elevation?latitude=${L.map(d => d.lat).join(',')}&longitude=${L.map(d => d.lng).join(',')}`).then(r => r.json())).elevation || [] } catch (e) { window.HZE.push(['elev', String(e)]) }
  for (const [n, d] of L.entries()) {
    const b = box(d.lat, d.lng), o = {at: [d.lat, d.lng], elev: elev[n] == null ? null : Math.round(elev[n])};
    // risk classes: ask the service at the pin, at 4 points 100 m away and at 8 points 200 m away
    const pts = [[0, 0]]; for (let a = 0; a < 4; a++) pts.push([100 * Math.cos(a * Math.PI / 2), 100 * Math.sin(a * Math.PI / 2)]); for (let a = 0; a < 8; a++) pts.push([200 * Math.cos(a * Math.PI / 4), 200 * Math.sin(a * Math.PI / 4)]);
    const cls = async (layer, dx, dy) => { const la = d.lat + dy / 111320, lo = d.lng + dx / (111320 * Math.cos(d.lat * Math.PI / 180)), e = 0.0002;
      const t = (await fetch(`${R}?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetFeatureInfo&LAYERS=${layer}&QUERY_LAYERS=${layer}&STYLES=&SRS=EPSG:4326&BBOX=${lo - e},${la - e},${lo + e},${la + e}&WIDTH=41&HEIGHT=41&X=20&Y=20&INFO_FORMAT=text/plain&FEATURE_COUNT=1`).then(r => r.text())).replace(/\s+/g, ' ');
      const m = t.match(/class = '([^']*)' red = '(\d+)' green = '(\d+)' blue = '(\d+)'/); if (m) col[norm(m[1])] = `rgb(${m[2]},${m[3]},${m[4]})`; return m ? norm(m[1]) : null };
    for (const [k, layer] of Object.entries(RL)) try {
      const v = await Promise.all(pts.map(p => cls(layer, p[0], p[1])));
      o[k] = {pin: v[0], near: [...new Set(v.slice(1).filter(x => x && x !== v[0]))]};
    } catch (e) { window.HZE.push([d.id, k, String(e)]) }
    const zone = async (base, layer) => { const px = await img(base, layer, b); let near = false; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (inside(x, y) && px[(y * N + x) * 4 + 3] > 10) near = true; return {pin: px[(c * N + c) * 4 + 3] > 10, near} };
    try { o.zari = await zone(Z, 'ZARI') } catch (e) { window.HZE.push([d.id, 'zari', String(e)]) }
    try { o.seaflood = {t100: await zone(I, 'NZ.Flood.MarinaT100'), t500: await zone(I, 'NZ.Flood.MarinaT500')} } catch (e) { window.HZE.push([d.id, 'seaflood', String(e)]) }
    try { o.riverflood = {t100: await zone(I, 'NZ.Flood.FluvialT100'), t500: await zone(I, 'NZ.Flood.FluvialT500')} } catch (e) { window.HZE.push([d.id, 'riverflood', String(e)]) }
    window.HZOUT[d.id] = o;
  }
  window.HZCOL = col;
  window.HZD = 1;
})();
