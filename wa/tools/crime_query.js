// Reads WA Police offences by suburb from the public crime report. Fills tools/data/crime.json by hand.
// 1. Open https://www.wa.gov.au/organisation/western-australia-police-force/crime-statistics in the built-in browser and open the interactive report.
// 2. Run HOOK in that tab, then click "Offences by financial year" and open the Suburb list, so that the page sends its own queries.
// 3. Set SUB (capital letters) and FY, run QUERY. Columns: burglary, car_theft, theft (Stealing), damage, assault (Non-Family), robbery, totals per year.
// Check one suburb against the numbers the report shows. If the page changed, use its Suburb filter by hand instead.
/* HOOK */
window.CAP=[];{const X=XMLHttpRequest.prototype,s=X.send,o=X.open,h=X.setRequestHeader;
X.open=function(m,u){this._u=u;this._h={};return o.apply(this,arguments)};X.setRequestHeader=function(k,v){this._h[k]=v;return h.apply(this,arguments)};
X.send=function(b){if(/querydata/.test(this._u))CAP.push({u:this._u,h:this._h,b});return s.apply(this,arguments)}}
/* QUERY */
window.crime=async(SUB,FY='2025-26')=>{const c=(s,p)=>({Column:{Expression:{SourceRef:{Source:s}},Property:p}}),v=x=>[{Literal:{Value:`'${x}'`}}],is=(a,l)=>({Condition:{In:{Expressions:[a],Values:l.map(v)}}});
const b=JSON.parse(CAP[CAP.length-1].b),q=b.queries[0].Query.Commands[0].SemanticQueryDataShapeCommand;
const sel=[{...c('s','Sub_Txt'),Name:'s'},{...c('h','Offence Type'),Name:'t'},{Measure:{Expression:{SourceRef:{Source:'a'}},Property:'# Offences (0+)'},Name:'m'}];
q.Query={Version:2,From:[['s','Offences Combined Minister Hierarchy'],['d','Dates'],['h','Offence Hierarchy'],['a','All Measures'],['r','Region Selection']].map(([Name,Entity])=>({Name,Entity,Type:0})),Select:sel,Where:[is(c('d','Partial FY'),[FY]),is(c('s','Sub_Txt'),SUB),is(c('r','Region Select'),['All'])]};
q.Binding={Primary:{Groupings:[{Projections:[0,1,2]}]},DataReduction:{DataVolume:4,Primary:{Window:{Count:5000}}},Version:1};b.queries=[b.queries[0]];delete b.queries[0].CacheKey;
const l=CAP[CAP.length-1],t=await new Promise(ok=>{const x=new XMLHttpRequest();x.open('POST',l.u);for(const k in l.h)x.setRequestHeader(k,l.h[k]);x.onload=()=>ok(x.responseText);x.send(JSON.stringify(b))});
const ds=JSON.parse(t).results[0].result.data.dsr.DS[0],S=ds.PH[0].DM0[0].S,out={};let p=[];
for(const r of ds.PH[0].DM0){const k=[...r.C],w=S.map((s,i)=>{if((r.R||0)>>i&1)return p[i];const x=k.shift();return s.DN&&typeof x==='number'?ds.ValueDicts[s.DN][x]:x});p=w;const o=out[w[0]]=out[w[0]]||{total:0};o[w[1]]=+w[2];o.total+=+w[2]}return out};
