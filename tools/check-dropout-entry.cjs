const {spawn}=require('node:child_process');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const out=path.resolve('output/dropout-review-20260930/entry-browser');fs.mkdirSync(out,{recursive:true});
const base=process.env.SJD_REVIEW_BASE||'http://localhost:3059';
const port=21000+Math.floor(Math.random()*1000),pause=ms=>new Promise(r=>setTimeout(r,ms));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--disable-gpu','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-dropout-'+process.pid)}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws;const results=[];const errors=[];
 try{
  let pages;
  for(let i=0;i<100;i++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.some(p=>p.type==='page'))break;}catch{}await pause(200);}
  ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
  let seq=0;const pending=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result);}}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);};
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
  const until=async expr=>{for(let i=0;i<120;i++){if(await run(`Boolean(${expr})`))return;await pause(200);}throw Error('Timeout '+expr);};
  await send('Runtime.enable');await send('Page.enable');
  await send('Page.addScriptToEvaluateOnNewDocument',{source:"sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');"});
  for(const width of [320,390,1366]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:width<900});
   await send('Page.navigate',{url:base+'/?step=a5&qa=1'});
   await until("location.search.includes('step=a5') && document.readyState==='complete' && document.querySelector('.entry-concern') && Object.keys(document.querySelector('.entry-concern')).some(k=>k.startsWith('__reactProps'))");
   await pause(500);
   await run("document.querySelector('.entry-concern').click()");
   await pause(500);
   const result=await run(`(()=>{const a=document.getElementById('entry-next-action'),b=a.querySelector('button'),r=b.getBoundingClientRect(),hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {active:document.activeElement.outerHTML.slice(0,180),top:r.top,scrollY,buttonHeight:r.height,width:innerWidth,enabled:!b.disabled,focused:document.activeElement===b,visible:r.top>=0&&r.bottom<=innerHeight,clickable:hit===b||b.contains(hit),overflow:document.documentElement.scrollWidth>innerWidth+1,selection:a.innerText.includes('선택됨'),mainLandmarks:document.querySelectorAll('[role="main"],main').length};})()`);
   assert.ok(result.enabled&&result.focused&&result.visible&&result.clickable&&result.selection,JSON.stringify(result));assert.equal(result.overflow,false);assert.equal(result.mainLandmarks,1);
   results.push(result);
   const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,`selected-${width}.png`),Buffer.from(shot.data,'base64'));
   await send('Page.navigate',{url:base+'/?step=a4b&qa=1'});
   await until("location.search.includes('step=a4b') && document.readyState==='complete' && document.querySelector('.entry-axis-grid')");
   assert.ok(await run("document.body.innerText.includes('MBTI 유형') && document.body.innerText.includes('건너뛰어도')"));
  }
  await send('Emulation.setDeviceMetricsOverride',{width:1366,height:1000,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:pathToFileURL(path.resolve('output/dropout-review-20260930/review.html')).href});
  await until("document.querySelectorAll('table').length>=3");
  const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,'report-preview.png'),Buffer.from(shot.data,'base64'));
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({base,results,errors,method:'actual browser focus, visibility, hit-testing; no human participants'},null,2));
  console.log('PASS: 320 / 390 / 1366 selection-to-action checks and report preview');
  await send('Browser.close').catch(()=>{});
 }catch(e){fs.writeFileSync(path.join(out,'failure.json'),JSON.stringify({error:String(e),results,errors},null,2));throw e;}
 finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
