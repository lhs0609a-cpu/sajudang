const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process');const {pathToFileURL}=require('node:url');
const out=path.resolve('output/experience-10000');const port=20601;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-review-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
 let ws;try{
  let pages;for(let n=0;n<100;n++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.length)break}catch{}await sleep(100)}
  ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let seq=0;const pending=new Map(),errors=[];const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq,t=setTimeout(()=>reject(Error(method+' timeout')),30000);pending.set(id,{resolve:v=>{clearTimeout(t);resolve(v)},reject:e=>{clearTimeout(t);reject(e)}});ws.send(JSON.stringify({id,method,params}))});
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)(m.error?p.reject(m.error):p.resolve(m.result))}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text)};
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
  await send('Page.enable');await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:pathToFileURL(path.join(out,'review.html')).href});await sleep(1000);
  const report=await run(`({title:document.title,tables:document.querySelectorAll('table').length,rows:document.querySelectorAll('tbody tr').length,missing:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.querySelector(a.getAttribute('href'))).length})`);
  assert.ok(report.tables>=6);assert.equal(report.missing,0);
  const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,'review-preview.png'),Buffer.from(shot.data,'base64'));
  await send('Page.navigate',{url:pathToFileURL(path.join(out,'human-review.html')).href});await sleep(1000);
  const kit=await run(`({cases:document.querySelector('#case').options.length,ratings:document.querySelectorAll('[data-v]').length,sections:document.querySelectorAll('.case').length})`);
  assert.equal(kit.cases,40);assert.equal(kit.ratings,50);assert.equal(kit.sections,2);
  const exported=await run(`(async()=>{document.querySelector('#reviewer').value='automated-artifact-check';document.querySelector('[data-v]').value='3';document.querySelector('#save').click();let blob;URL.createObjectURL=b=>{blob=b;return 'blob:qa'};HTMLAnchorElement.prototype.click=function(){};document.querySelector('#export').click();return JSON.parse(await blob.text())})()`);
  assert.equal(exported.results.length,1);assert.equal(exported.results[0].ratings.length,1);assert.equal(exported.results[0].ratings[0].rating,3);
  assert.ok(exported.results[0].axis_scores.every(v=>Object.values(v.scores).every(score=>score===null)),'An incomplete human rating must remain unscored');
  const completeAxis=await run(`(async()=>{[...document.querySelectorAll('[data-v="0"][data-axis="0"]')].forEach((s,i)=>s.value=i===4?'3':'4');document.querySelector('#save').click();let blob;URL.createObjectURL=b=>{blob=b;return 'blob:qa'};document.querySelector('#export').click();return JSON.parse(await blob.text())})()`);
  assert.equal(Object.values(completeAxis.results[0].axis_scores[0].scores).filter(v=>v===95).length,1,'Four 4s and a 3 yield 95, not a fabricated 100');
  // Do not save these artificial QA ratings as participant responses.
  assert.equal(errors.length,0);fs.writeFileSync(path.join(out,'artifact-check.json'),JSON.stringify({report,kit,export_verified:true,errors,synthetic_ratings_saved:false},null,2));
  console.log('PASS report anchors, 40 blind pairs, 50 rating controls, explicit-only JSON export');
 }finally{if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
