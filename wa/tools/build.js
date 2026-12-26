const fs=require('fs'),path=require('path');
const {H,AREA,R,BUDGET,RATE,FEES,duty,allin}=require('./data.js');
const day='2026-12-26';
const eur=n=>'€'+Math.round(n).toLocaleString('en-GB'),aud=n=>'A$'+Math.round(n).toLocaleString('en-GB');
const listings=H.map(h=>{
  const a=AREA[h.a],total=allin(h),e=total/RATE,left=BUDGET-e;
  const building=[h.bd+' bedrooms'+(h.bn?' '+h.bn:''),h.ba+' bathrooms',h.m?h.m+' m² floor area'+(h.mn?' ('+h.mn+')':''):'floor area not given','on a '+h.pl+' m² plot',h.yr?'built '+h.yr:'build year not given'].join(', ')+(h.x?'. '+h.x:'')+'.';
  return {id:String(h.n),title:h.t,region:a.r,area:null,area_notes:'',fields:{
    'Price / all-in':`**${h.pt}. All-in ${aud(total)} / ≈${eur(e)}** with ${aud(duty(h.p))} transfer duty at the local-buyer rate and ${aud(FEES)} for settlement agent, registration and inspections (my estimate). ${left>=0?eur(left)+' is left under the €600,000 budget.':eur(-left)+' over the €600,000 budget.'}`,
    'Verdict':h.v+'.','Building':building,'Pool':'Private pool. The advert says: '+h.pool+'.',
    'School':h.s+'. Number in brackets: unofficial 2026 score out of 100, national average 50 ([SchoolRank](https://schoolrank.com.au)).',
    'Hospital':`${a.hosp}: ${h.h[1]} km, about ${h.h[0]} min by car.`,'Shops':h.shop+' by car.',
    'Dive':`${h.d}. ${a.dive}.`,'Surf':`${h.f}. ${a.surf}.`,
    'Risk':h.k+' Nobody has viewed the house or checked the title, approvals or pool fence.','Agent':h.ag},
   links:[{label:'Original listing (REIWA)',url:R+h.u},...(h.u2?[{label:h.u2[0],url:h.u2[1]}]:[])],
   price_aud:h.p,allin_aud:Math.round(total),price_eur:Math.round(h.p/RATE),allin_eur:Math.round(e),works_eur:0,
   lat:h.ll[0],lng:h.ll[1],status:'listed (checked 26 Dec 2026)',found:day,added:day,over_budget:e>BUDGET,status_code:'live',photo:h.ph||null,photo_note:h.pn||''};
});
fs.writeFileSync(path.join(__dirname,'..','listings.json'),JSON.stringify({updated:day,budget_eur_allin:BUDGET,aud_per_eur:RATE,listings},null,1)+'\n');
