// Paste into a browser tab opened on https://services.slip.wa.gov.au/ (the State's public map server).
// await check([{id:1,no:'2',road:'MOONDAR',loc:'DALYELLUP'}]) returns, for the exact land parcel:
// centre point, bush fire prone status, mapped floodplain, ground height, road noise zone, metres to the high-tide line.
const S='/public/rest/services/SLIP_Public_Services/',J=async u=>(await fetch(u)).json();
const q=(svc,id,p)=>J(S+svc+'/MapServer/'+id+'/query?'+new URLSearchParams({f:'json',inSR:4326,outSR:4326,outFields:'*',returnGeometry:'false',...p}));
const at=(la,lo,ex={})=>({geometry:lo+','+la,geometryType:'esriGeometryPoint',spatialRel:'esriSpatialRelIntersects',...ex});
const near=(m)=>({distance:m,units:'esriSRUnit_Meter'});
const metres=(la,lo,a,o)=>Math.hypot((la-a)*111200,(lo-o)*111200*Math.cos(la*Math.PI/180));
function toSeg(la,lo,p,r){const k=Math.cos(la*Math.PI/180)*111200,X=[(p[0]-lo)*k,(p[1]-la)*111200],Y=[(r[0]-lo)*k,(r[1]-la)*111200],dx=Y[0]-X[0],dy=Y[1]-X[1];
 const t=Math.max(0,Math.min(1,-(X[0]*dx+X[1]*dy)/((dx*dx+dy*dy)||1)));return Math.hypot(X[0]+t*dx,X[1]+t*dy)}
async function one(h){const o={id:h.id};
 if(h.road){const g=await q('Places_and_Addresses',4,{where:`road_name='${h.road}' AND locality='${h.loc}' AND road_number_1='${h.no}'`,returnGeometry:'true'});
  const f=(g.features||[]).filter(x=>x.geometry);if(f.length){const r=f[0].geometry.rings[0];o.n=f.length;h.la=r.reduce((a,p)=>a+p[1],0)/r.length;h.lo=r.reduce((a,p)=>a+p[0],0)/r.length;o.exact=1}}
 if(!h.la)return {...o,error:'address not found'};
 o.ll=[+h.la.toFixed(6),+h.lo.toFixed(6)];const P=at(h.la,h.lo);
 const [b,f1,f2,f3,n,c]=await Promise.all([J('/public/rest/services/Landgate_Public_Maps/Map_of_Bush_Fire_Prone_Areas_3/MapServer/11/query?'+new URLSearchParams({f:'json',inSR:4326,outFields:'*',returnGeometry:'false',...P})),
  q('Water',21,P),q('Water',8,P),q('Water',54,P),q('Property_and_Planning',100,P),q('Terrain',0,{...P,...near(60)})]);
 const bad=[b,f1,f2,f3,n,c].filter(x=>x.error).length;if(bad)o.failed=bad;
 const has=x=>(x.features||[]).length>0;
 o.bush=has(b)?(b.features[0].attributes.designation||b.features[0].attributes.Designation||'yes'):0;o.flood=has(f1)||has(f2)||has(f3)?1:0;o.noise=has(n)?1:0;
 const e=(c.features||[]).map(x=>x.attributes.elevation_m);if(e.length)o.elev=[Math.min(...e),Math.max(...e)];
 for(const m of [300,800,2000,5000]){const t=await q('Environment',86,{...P,...near(m),returnGeometry:'true'});let d=1e9;for(const x of t.features||[])for(const pth of x.geometry.paths||[])for(let i=1;i<pth.length;i++)d=Math.min(d,toSeg(h.la,h.lo,pth[i-1],pth[i]));if(d<=m){o.sea=Math.round(d);break}}
 return o}
async function check(list){const r=[];for(let i=0;i<list.length;i+=3)r.push(...await Promise.all(list.slice(i,i+3).map(h=>one(h).catch(e=>({id:h.id,error:String(e)})))));return r}
