// uitest.mjs <profilordner> <screenshotordner> [teil von bildIDs]: prüft index.html in Chrome headless über file://
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL,fileURLToPath} from 'node:url';
const [,,prof,shots,teil='0',von='1',bilder='']=process.argv,B=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+prof,'--window-size=1700,950','--no-first-run','--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1','about:blank'],{stdio:['ignore','ignore','pipe']});
const kill=setTimeout(()=>{console.log('Zeitlimit');ch.kill();process.exit(2)},110000);
const url=await new Promise(r=>{let b='';ch.stderr.on('data',d=>{b+=d;const m=b.match(/ws:\/\/\S+/);if(m)r(m[0])})});
const ws=new WebSocket(url);await new Promise(r=>ws.onopen=r);let n=0;const w={},ctx={},errs=[];
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)w[m.id]?.(m);else if(m.method==='Runtime.executionContextCreated'){const c=m.params.context;if(c.auxData?.isDefault)ctx[c.auxData.frameId]=c.id}else if(m.method==='Runtime.exceptionThrown')errs.push((m.params.exceptionDetails.url||'')+' '+(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).slice(0,160))};
const send=(method,params={},sessionId)=>new Promise(r=>{const id=++n;w[id]=r;ws.send(JSON.stringify({id,method,params,sessionId}))});
const {result:{targetInfos}}=await send('Target.getTargets');
const {result:{sessionId:S}}=await send('Target.attachToTarget',{targetId:targetInfos.find(t=>t.type==='page').targetId,flatten:true});
await send('Page.enable',{},S);await send('Runtime.enable',{},S);
await send('Page.navigate',{url:pathToFileURL(path.join(B,'index.html')).href},S);
const ev=async(x,c)=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true,contextId:c},S);if(r.result?.exceptionDetails)throw Error(r.result.exceptionDetails.exception?.description);return r.result?.result?.value};
const sleep=t=>new Promise(r=>setTimeout(r,t));const until=async(f,t=6000)=>{for(const e=Date.now()+t;Date.now()<e;){try{const v=await f();if(v)return v}catch{}await sleep(60)}return null};
const frame=async()=>{const t=(await send('Page.getFrameTree',{},S)).result.frameTree;return ctx[t.childFrames?.[0]?.frame.id]};
const shot=async f=>fs.writeFileSync(path.join(shots,f+'.png'),Buffer.from((await send('Page.captureScreenshot',{},S)).result.data,'base64'));
await until(()=>ev('typeof D!=="undefined"&&!!D'));
const R=(await ev('Object.values(D.r).map(r=>({id:r.id,st:r.stellen,fs:r.fehlerstatus,fe:r.fehler.length}))')).filter((r,i)=>i%+von===+teil);
let ok=0,bad=[];const shotIds=bilder?bilder.split(',').map(Number):[R.find(r=>r.fs==='korrekt'&&r.st.length)?.id,R.find(r=>r.fs!=='korrekt'&&r.st.length)?.id,R.find(r=>r.st.some(s=>s.bild))?.id];
for(const r of R){await ev(`show(${r.id})`);if(r.fe&&!(await ev(`document.querySelectorAll('#det .t mark.r').length`)))bad.push(`#${r.id}: Fehleraussage links nicht markiert`);
 for(let k=0;k<r.st.length;k++){await ev(`go(${k})`);
  const v=await until(async()=>ev(`(()=>{const t=document.querySelector('.bc.sel');if(!t||!(' '+t.dataset.a+' ').includes(' ${r.st[k].anker} '))return 0;const b=t.getBoundingClientRect();return b.height>0&&b.bottom>0&&b.top<innerHeight&&t.classList.contains('err')>=${r.fs!=='korrekt'}?1:0})()`,await frame()));
  v?ok++:bad.push(`#${r.id} Stelle ${k+1} (${r.st[k].seite}) nicht sichtbar`)}
 if(shotIds.includes(r.id)){await ev('go(0)');await sleep(2500);await shot('review-'+r.id)}}
const t=R.find(r=>r.st.length),da=x=>until(async()=>ev(`document.readyState==='complete'&&decodeURIComponent(location.pathname).endsWith('/${x.st[0].seite}')&&[...document.querySelectorAll('.bc.sel')].some(e=>(' '+e.dataset.a+' ').includes(' ${x.st[0].anker} '))`,await frame()));
const o=R.find(r=>r.st.length&&!r.st.some(s=>s.seite===t.st[0].seite));if(o){await ev(`show(${o.id})`);if(!await da(o))bad.push('Seitenwechsel zu #'+o.id)}
await ev(`show(${t.id})`);if(!await da(t))bad.push('Seitenwechsel zurück zu #'+t.id);
await ev(`document.querySelector('.bc').click()`,await frame());await sleep(300);
const back=await ev('cur'),m=await ev(`document.querySelector('.bc').dataset.i`,await frame());
const flt=await ev(`(()=>{$('ff').value='korrekt';list();const a=vis().length;$('ff').value='';$('q').value='#${t.id}';list();const b=vis().length;$('q').value='';list();return [a,b,vis().length]})()`);
console.log(`Stellen sichtbar: ${ok}, Probleme: ${bad.length}`);bad.forEach(x=>console.log('  '+x));
console.log('Rückklick:',m?.split(' ').includes(String(back))?'ok':'FEHLER',back,'aus',m,'| Filter [korrekt,#ID,bearbeitet]:',flt,'| Screenshots:',shotIds.join(','));
const wn=await ev(`($('wb').click(),[W.length,document.querySelectorAll('#det .wid').length])`);if(wn[0]!==wn[1])bad.push('Widerspruchsliste unvollständig');console.log('IG-Widersprüche:',wn);if(teil==='0')await shot('widersprueche');
console.log('JS-Fehler:',[...new Set(errs)]);clearTimeout(kill);ch.kill();process.exit(bad.length?1:0);
