// node uitest.mjs <leerer Profilordner> <Screenshotordner> [Teil|ui] [von]: prüft index.html in Chrome headless über file://
// Teile laufen unabhängig: für kurze Laufzeit mit eigenem Profilordner gleichzeitig starten.
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL,fileURLToPath} from 'node:url';
const [,,prof,shots,teil='0',von='1']=process.argv,B=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+prof,'--window-size=1700,950','--no-first-run','--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1','about:blank'],{stdio:['ignore','ignore','pipe']});
process.on('uncaughtException',e=>{console.log('Testfehler:',e.message);ch.kill();process.exit(1)});
const kill=setTimeout(()=>{console.log('Zeitlimit');ch.kill();process.exit(2)},110000);
const url=await new Promise(r=>{let b='';ch.stderr.on('data',d=>{b+=d;const m=b.match(/ws:\/\/\S+/);if(m)r(m[0])})});
const ws=new WebSocket(url);await new Promise(r=>ws.onopen=r);let n=0;const w={},ctx={},errs=[];
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)w[m.id]?.(m);else if(m.method==='Runtime.executionContextCreated'){const c=m.params.context;if(c.auxData?.isDefault)ctx[c.auxData.frameId]=c.id}else if(m.method==='Runtime.exceptionThrown')errs.push((m.params.exceptionDetails.url||'').split('/').pop()+' '+(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).slice(0,160))};
const send=(method,params={},sessionId)=>new Promise(r=>{const id=++n;w[id]=r;ws.send(JSON.stringify({id,method,params,sessionId}))});
const {result:{targetInfos}}=await send('Target.getTargets');const {result:{sessionId:S}}=await send('Target.attachToTarget',{targetId:targetInfos.find(t=>t.type==='page').targetId,flatten:true});
await send('Page.enable',{},S);await send('Runtime.enable',{},S);await send('Page.navigate',{url:pathToFileURL(path.join(B,'index.html')).href},S);
const ev=async(x,c)=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true,contextId:c},S);if(r.result?.exceptionDetails)throw Error(r.result.exceptionDetails.exception?.description);return r.result?.result?.value};
const sleep=t=>new Promise(r=>setTimeout(r,t)),until=async(f,t=6000)=>{for(const e=Date.now()+t;Date.now()<e;){try{const v=await f();if(v)return v}catch{}await sleep(50)}return null};
const fr=async i=>ctx[(await send('Page.getFrameTree',{},S)).result.frameTree.childFrames?.[i]?.frame.id];
const shot=async f=>fs.writeFileSync(path.join(shots,f+'.png'),Buffer.from((await send('Page.captureScreenshot',{},S)).result.data,'base64'));
await until(()=>ev('typeof D!=="undefined"&&!!D'));
const bad=[];let ok=0;const sicht=(i,s,h)=>until(async()=>ev(`(()=>{if(!decodeURIComponent(location.pathname).endsWith('/${s}'))return 0;const L=[...document.querySelectorAll('.vsel')].filter(e=>e.dataset.h=='${h}');if(!L.length)return 0;return L.some(e=>{const b=e.getBoundingClientRect();return b.width>0&&b.bottom>0&&b.top<innerHeight&&b.right>0&&b.left<innerWidth})?1:0})()`,await fr(i)));
// Je Kommentar alle Seiten, je Seite die erste zugeordnete Stelle
const T=(await ev(`D.k.map(c=>c.id).filter(i=>U[i].status!=='nicht').map(i=>({i,L:(SK[i]||[]).map((x,k)=>({...x,k,a:P[x.s].art}))}))`)).filter((_,i)=>teil!=='ui'&&i%+von===+teil);
for(const t of T){await ev(`show(${t.i})`);const d={};for(const x of t.L){if(x.h==null||d[x.s])continue;d[x.s]=1;await ev(`go(${x.k})`);for(const i of [0,1])(await sicht(i,x.s,x.h))?ok++:bad.push(`#${t.i} ${x.s} Stelle ${x.h} ${i?'nachher':'vorher'} nicht sichtbar`)}}
if(teil==='ui'){
 const x=await ev(`(()=>{const s=D.s.find(s=>s.n==='workflowmanagement.html');seite(s.n);return s.h.length})()`);await sleep(2500);await shot('v-seite');
 await ev('scrollTo(0,3000)',await fr(1));await sleep(600);console.log('Mitscrollen (vorher, nachher):',await ev('scrollY',await fr(0)),await ev('scrollY',await fr(1)));
 await ev('show(83)');await sleep(2000);await shot('v-kommentar');await ev('show(239)');await sleep(2500);await shot('v-profil');await ev('show(50)');await sleep(2500);await shot('v-bild');
 await ev('show(83)');await sleep(1500);await ev(`document.querySelector('[data-h].vn').click()`,await fr(1));await sleep(300);console.log('Klick in Seite öffnet:',await ev('mode+cur'));
 await ev('show(119)');await sleep(300);await shot('v-nicht');console.log('Bilder defekt:',await (async()=>{await ev(`seite('interactions.html')`);await sleep(2000);const r=[];for(const i of [0,1])r.push(await ev(`[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src.split('/').pop())`,await fr(i)));return JSON.stringify(r)})());
 // Navigation über das IG-Menü und über Links im Text, danach Zurück im Browser
 const klick=async(i,sel)=>ev(`document.querySelector(${JSON.stringify(sel)}).click()`,await fr(i)),da=async(s,o=['vorher','nachher'])=>{for(const i of [0,1])if(!await until(async()=>ev(`document.readyState==='complete'&&decodeURIComponent(location.pathname).endsWith('/${o[i]}/${s}')`,await fr(i))))return bad.push('Navigation zu '+s+', Seite '+i)};
 await ev('show(83)');await da('Sub_UC_eMed_03.html');await sleep(500);if(!await ev(`!!document.querySelector('#segment-navbar').offsetHeight`,await fr(1)))bad.push('Menü nicht sichtbar');
 await klick(1,'#segment-navbar .navbar-toggle');await sleep(600);await klick(1,'#segment-navbar .dropdown-toggle');await sleep(500);await ev('scrollTo(0,0)',await fr(1));await sleep(400);await shot('v-menue');
 await klick(1,'#segment-navbar a[href="workflowmanagement.html"]');await da('workflowmanagement.html');await sleep(800);await shot('v-navigiert');console.log('Menü rechts:',await ev(`[mode,cur,at,$('pos').textContent,document.querySelectorAll('.vsel').length]`));
 await klick(0,'#segment-navbar a[href="actors.html"]');await da('actors.html',['gleich','gleich']);await sleep(500);await shot('v-gleich');console.log('Unverändert:',await ev(`[cur,$('pos').textContent]`));
 await klick(0,'#segment-navbar a[href="background.html"]');await da('background.html');await klick(1,'#segment-content a[href="design_choices.html#versionierte-referenzen"]');await da('design_choices.html');await sleep(900);console.log('Link mit Anker:',await ev(`[cur,at,$('pos').textContent]`),await ev('Math.round(scrollY)',await fr(0)),await ev('Math.round(scrollY)',await fr(1)));
 const zur=[];for(let i=0;i<4;i++){await ev('history.back()');await sleep(1200);zur.push(await ev('String(cur)'))}console.log('Zurück:',zur.join(' < '));if(zur.join()!=='background.html,actors.html,workflowmanagement.html,83')bad.push('Verlauf');
 await ev(`(()=>{$('ms').click();$('fp').value='dosages.html';$('fp').dispatchEvent(new Event('input'))})()`);await da('dosages.html');await ev(`(()=>{$('fp').value='';$('fp').dispatchEvent(new Event('input'))})()`);
 console.log('Filter:',await ev(`(()=>{mode='k';const r=[];for(const v of ['','g','geaendert','teilweise','nicht']){$('fs').value=v;list();r.push(vis().length)}$('fs').value='';$('q').value='#5';list();r.push(vis().length);$('q').value='ETag';list();r.push(vis().length);return r})()`))}
console.log(`Teil ${teil}/${von}: ${T.length} Kommentare, Stellen sichtbar: ${ok}, Probleme: ${bad.length}`);bad.slice(0,25).forEach(x=>console.log('  '+x));console.log('JS-Fehler:',[...new Set(errs)].slice(0,8));clearTimeout(kill);ch.kill();process.exit(bad.length?1:0);
