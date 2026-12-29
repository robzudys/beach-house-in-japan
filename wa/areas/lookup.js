// Finds the area guide that belongs to a house. Used by the map and by the guide pages.
// 1) a house id listed in the guide wins; 2) otherwise the guide of the nearest known house, up to 20 km away.
// So a new house near an old one gets its guide with no extra work.
window.areaOf=(areas,h)=>{
  const own=areas.find(a=>a.houses.includes(h.id));if(own)return own;
  let best=null,km=20;
  for(const a of areas)for(const [lat,lng] of a.points){
    const d=Math.hypot(lat-h.lat,(lng-h.lng)*Math.cos(h.lat*Math.PI/180))*111.2;
    if(d<km){km=d;best=a}
  }
  return best;
};
