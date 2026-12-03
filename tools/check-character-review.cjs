const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process');const {pathToFileURL}=require('node:url');
const out=path.resolve('output/characters-easy-20261001'),sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const port=23740,browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-character-review-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});let ws;
 try{
  let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break;}catch{}await sleep(100);}
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
  let seq=0;const pending=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data),p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result);}};
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
  const run=async expression=>(await send('Runtime.evaluate',{expression,returnByValue:true})).result.value;
  await send('Page.enable');await send('Page.navigate',{url:pathToFileURL(path.join(out,'report.html')).href});await sleep(500);
  assert.equal(await run('document.querySelectorAll("#concern option").length'),7);
  for(const concern of ['real_estate','work','money','love','people','health','dir']){
   await run(`document.querySelector('#concern').value=${JSON.stringify(concern)};document.querySelector('#concern').dispatchEvent(new Event('change'))`);
   assert.equal(await run('document.querySelectorAll("article").length'),20);
   assert.equal(await run('[...document.querySelectorAll("blockquote")].filter(e=>e.textContent.trim()).length'),20);
  }
  await run("document.querySelector('#concern').value='real_estate';document.querySelector('#concern').dispatchEvent(new Event('change'))");
  for(const width of [390,1366]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});await sleep(100);
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,`review-${width}.png`),Buffer.from(shot.data,'base64'));
  }
  console.log('Review gallery: 7 concerns, 20 characters, 2 viewport widths passed');
 }finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
