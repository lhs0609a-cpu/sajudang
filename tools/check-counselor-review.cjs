// Render the exported review at two widths; this is not a deployed app test.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {pathToFileURL}=require('node:url'),{spawn}=require('node:child_process');
const assert=require('node:assert/strict');
const out=path.resolve(process.argv[2] || 'output/counselor-continuity-20261023');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-counselor-review-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',
 `--user-data-dir=${profile}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
(async()=>{
 let ws;
 try{
  const portFile=path.join(profile,'DevToolsActivePort');
  for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
  const port=fs.readFileSync(portFile,'utf8').split('\n')[0];
  const tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject});
  let sequence=0;const pending=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result)}}};
  const send=(method,params={})=>new Promise((resolve,reject)=>{
   const id=++sequence,timer=setTimeout(()=>reject(Error(method+' timeout')),15000);
   pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});
   ws.send(JSON.stringify({id,method,params}));
  });
  const run=async expression=>{
   const result=await send('Runtime.evaluate',{expression,returnByValue:true});
   assert.ok(!result.exceptionDetails);return result.result.value;
  };
  await send('Page.enable');
  const checks=[];
  for(const width of [390,1366]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:pathToFileURL(path.join(out,'review.html')).href});
   let ready=false;
   for(let i=0;i<100;i++){ready=await run("document.querySelectorAll('[data-review-card]').length===20");if(ready)break;await pause(100)}
   assert.ok(ready,'20 counselor review cards');
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'no horizontal overflow');
   assert.ok(await run("document.body.innerText.includes('첫풀이') && document.body.innerText.includes('440개 결과')"));
   await run("document.querySelector('details[open]').scrollIntoView()");
   const shot=await send('Page.captureScreenshot',{format:'png'});
   fs.writeFileSync(path.join(out,`review-${width}.png`),Buffer.from(shot.data,'base64'));
   checks.push({width,cards:20,horizontalOverflow:false});
  }
  fs.writeFileSync(path.join(out,'review-browser-checks.json'),JSON.stringify({scope:'Exported review only',checks},null,2));
  console.log(JSON.stringify(checks));
 }finally{if(ws)ws.close();browser.kill();}
})().catch(error=>{console.error(error);process.exitCode=1});
