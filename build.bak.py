#!/usr/bin/env python3
"""Build the public (no-login) dashboard from the Claude artifact page.
Reads ../dashboard/index.html, swaps the Claude database for jobs.json + this-device storage,
writes index.html next to this script. Data lives in jobs.json (exported by the daily task)."""
import pathlib
here=pathlib.Path(__file__).parent
src=(here.parent/'dashboard'/'index.html').read_text()
KEY=(here/'w3f_key.txt').read_text().strip()
shim=r"""<script>
(()=>{const KEY=%r;const ping=o=>{const kind=o.type==='tailor'?'TAILOR':o.type==='company'?'COMPANY':'MARK';const id=o.jobId||o.id||'';
 fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},
 body:JSON.stringify({access_key:KEY,subject:'[job-picks] '+kind+' '+id,from_name:'Job picks dashboard',message:JSON.stringify({...o,at:new Date().toISOString()})})}).catch(()=>{})};const LS='jobpicks-local-v1';
const loc=()=>{try{return JSON.parse(localStorage.getItem(LS)||'{}')}catch(e){return {}}};const save=o=>{try{localStorage.setItem(LS,JSON.stringify(o))}catch(e){}};
const base={jobs:[],companies:[],requests:[],prefs:''};const subs={};
const view=n=>{const L=loc()[n]||{};const ids=new Set([...base[n].map(d=>d.id),...Object.keys(L)]);
 return [...ids].map(id=>{const b=base[n].find(d=>d.id===id)||{};const d=n==='requests'&&b.id?{...L[id],...b}:{...b,...(L[id]||{})};delete d.id;return {id,data:()=>d}}).filter(x=>Object.keys(x.data()).length)};
const emit=n=>(subs[n]||[]).forEach(cb=>cb({docs:view(n)}));
const ready=fetch('jobs.json?v='+Date.now()).then(r=>r.json()).then(j=>{base.jobs=j.jobs||[];base.companies=j.companies||[];base.requests=j.requests||[];base.prefs=j.prefs||''}).catch(()=>{});
const write=(path,data)=>{const [n,id]=path.split('/');const all=loc();all[n]=all[n]||{};all[n][id]={...(all[n][id]||{}),...data};save(all);emit(n);
 const j=(base.jobs.find(d=>d.id===id))||{};
 if(n==='requests'&&data.status==='requested')ping({type:'tailor',jobId:id,title:j.title||'',company:j.company||'',url:j.url||''});
 else if(n==='jobs'&&('status' in data||'skipReason' in data))ping({type:'mark',jobId:id,data});
 else if(n==='companies')ping({type:'company',id,data});};
window.claude={use:async()=>{await ready;return{
 collection:n=>({onSnapshot:cb=>{(subs[n]=subs[n]||[]).push(cb);cb({docs:view(n)})}}),
 doc:p=>({onSnapshot:cb=>{if(p==='meta/prefs')cb({exists:!!base.prefs,data:()=>({text:base.prefs})})},update:async d=>write(p,d),set:async d=>write(p,d)})}}};
})();
</script>
"""%KEY
out=src.replace('<script>\n{',shim+'<script>\n{',1)
reps=[('Marks, notes and CV requests are saved for everyone who can open this page.','Your marks and notes are saved on this device only. Your marks and notes are saved on this device; marks and CV requests are also sent to Claude (picked up within about an hour, 8:00–22:00 Berlin).'),
('Ready within about an hour (8:00–22:00 Berlin).','Tapping it sends the request to Claude automatically; the tailored files come back within a few hours.'),
("'Could not save: this account has view-only access. Ask the owner for Contributor access.'","'Could not save on this device.'"),
('<p class="empty">Could not load the data. Open this page on claude.ai while signed in.</p>','<p class="empty">Could not load the data. Check your connection and reload.</p>'),
('<p class="empty">The data is available after signing in to claude.ai.</p>','<p class="empty">Could not load the data.</p>'),
("requested:'Request sent — waiting for Claude'","requested:'Request sent — Claude picks it up within the hour'"),
('<meta name="viewport"','<meta name="robots" content="noindex,nofollow">\n<meta name="viewport"')]
for a,b in reps:
    assert a in out,a[:40]; out=out.replace(a,b)
(here/'index.html').write_text(out)
print('built',len(out))
