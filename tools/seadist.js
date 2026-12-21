// Distance (m) from a point to the nearest sea shoreline in Japan, from OpenStreetMap coastlines (Daylight v1.58).
// Usage: const sd = await makeSeaDist('https://robzudys.github.io/beach-house-in-japan/tools/data/coast.bin'); sd(lat,lng)
async function makeSeaDist(url){
  const buf=await (await fetch(url)).arrayBuffer();const a=new Int32Array(buf);const C=0.02,grid=new Map();
  const key=(i,j)=>i*100000+j;
  for(let k=0;k+3<a.length;k+=2){const y1=a[k],x1=a[k+1],y2=a[k+2],x2=a[k+3];if((y1===0&&x1===0)||(y2===0&&x2===0))continue;
    const i0=Math.floor(Math.min(y1,y2)/1e5/C),i1=Math.floor(Math.max(y1,y2)/1e5/C),j0=Math.floor(Math.min(x1,x2)/1e5/C),j1=Math.floor(Math.max(x1,x2)/1e5/C);
    for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++){const kk=key(i,j);let L=grid.get(kk);if(!L)grid.set(kk,L=[]);L.push(k)}}
  return (lat,lng)=>{const c=Math.cos(lat*Math.PI/180),i=Math.floor(lat/C),j=Math.floor(lng/C);let best=Infinity;
    for(let r=1;r<=6;r++){for(let di=-r;di<=r;di++)for(let dj=-r;dj<=r;dj++){if(r>1&&Math.abs(di)<r&&Math.abs(dj)<r)continue;const L=grid.get(key(i+di,j+dj));if(!L)continue;
      for(const k of L){const ay=(a[k]/1e5-lat)*111320,ax=(a[k+1]/1e5-lng)*111320*c,by=(a[k+2]/1e5-lat)*111320,bx=(a[k+3]/1e5-lng)*111320*c;
        const dx=bx-ax,dy=by-ay,l2=dx*dx+dy*dy;let t=l2?-(ax*dx+ay*dy)/l2:0;t=Math.max(0,Math.min(1,t));const d=Math.hypot(ax+t*dx,ay+t*dy);if(d<best)best=d}}
      if(best<(r-1)*C*111320*c)break}
    return best};
}
