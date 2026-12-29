{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const get=(u,o)=>fetch(u,o).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.json()});
let gone=[];try{gone=JSON.parse(localStorage.getItem('wam_deleted')||'[]')}catch(e){}
const isLive=h=>!h.deleted&&h.status_code!=='gone'&&!gone.includes(h.id);
// Houses for sale now, read from the same file as the map, so the daily update shows here too
Promise.all([get('areas.json',{cache:'no-cache'}),get('../listings.json',{cache:'no-store'})]).then(([areas,j])=>{
  const rate=j.fx_usd_per_aud,aud=v=>`A$${v.toLocaleString('en-US')} ($${Math.round(v*rate/1000)}k)`;
  const by={};let live=0,none=[];
  for(const h of j.listings.filter(isLive)){live++;const a=areaOf(areas,h);if(a)(by[a.slug]=by[a.slug]||[]).push(h);else none.push(h)}
  const box=document.getElementById('houses');
  if(box){
    const v=(by[box.dataset.area]||[]).sort((a,b)=>(a.allin_aud??9e9)-(b.allin_aud??9e9));
    box.innerHTML=v.length?v.map(h=>`<a class="house" href="../#house=${encodeURIComponent(h.id)}">${h.photo?`<img src="${esc(h.photo)}" alt="" loading="lazy" referrerpolicy="no-referrer">`:'<span class="noimg">No photo</span>'}
      <span><b>${esc(h.id)}. ${esc(h.title)}</b><br>${h.price_aud?'Price '+aud(h.price_aud):'No price given'}${h.allin_aud?'<br>All-in about '+aud(h.allin_aud):''}</span></a>`).join(''):'<p>No house for sale here on the map right now.</p>';
    const n=document.getElementById('hcount');if(n)n.textContent=v.length;
  }
  document.querySelectorAll('[data-count]').forEach(e=>{const n=(by[e.dataset.count]||[]).length;e.textContent=n+(n===1?' house':' houses');e.closest('.area').dataset.n=n});
  const t=document.getElementById('total');if(t)t.textContent=live;
  const u=document.getElementById('unplaced');
  if(u&&none.length){u.hidden=false;u.textContent=`No guide yet for: ${none.map(h=>h.id+'. '+h.title).join('; ')}.`}
}).catch(e=>{console.error(e);const b=document.getElementById('houses');if(b)b.innerHTML='<p>The houses could not be loaded. Open the map to see them.</p>'});

// Guide list: search and sort
const list=document.getElementById('list');
if(list){
  const groups=[...list.querySelectorAll('.group')],cards=[...list.querySelectorAll('.area')],flat=document.getElementById('flat');
  const home=new Map(cards.map(c=>[c,c.parentElement]));
  const run=()=>{
    const q=document.getElementById('q').value.trim().toLowerCase(),s=document.getElementById('sort').value;
    cards.forEach(c=>c.hidden=!!q&&!c.dataset.text.includes(q));
    if(s==='place')cards.forEach(c=>home.get(c).append(c));
    else{const dir=s==='rain'?1:-1;[...cards].sort((a,b)=>dir*((+a.dataset[s]||0)-(+b.dataset[s]||0))).forEach(c=>flat.append(c))}
    groups.forEach(g=>g.hidden=s!=='place'||![...g.querySelectorAll('.area')].some(c=>!c.hidden));
    document.getElementById('none').hidden=cards.some(c=>!c.hidden);
  };
  document.getElementById('q').addEventListener('input',run);document.getElementById('sort').addEventListener('change',run);
}
// Weather charts: show the month under the pointer or the keyboard focus
document.querySelectorAll('.chart').forEach(c=>{
  const out=c.querySelector('.tip'),base=out.textContent;
  const show=e=>{const m=e.target.closest('[data-t]');if(m)out.textContent=m.dataset.t};
  c.addEventListener('pointerover',show);c.addEventListener('focusin',show);c.addEventListener('click',show);
  c.addEventListener('pointerleave',()=>out.textContent=base);
});
document.querySelectorAll('img').forEach(i=>i.addEventListener('error',()=>{i.closest('figure')?.remove();i.classList.add('bad')}));
}
