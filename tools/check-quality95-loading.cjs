// Production lab navigation checks. Not field Core Web Vitals or a load test.
const {spawn}=require('node:child_process');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const base=process.env.SJD_QA_BASE;
assert.ok(base?.startsWith('https://'),'Provide the deployed HTTPS origin in SJD_QA_BASE');
const out=process.env.SJD_QA_OUTPUT;
assert.ok(out,'Provide SJD_QA_OUTPUT');
const port=23200+Math.floor(Math.random()*500),pause=ms=>new Promise(r=>setTimeout(r,ms));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-loading-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws;
 try{
  let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(p=>p.type==='page'))break}catch{}await pause(100)}
  ws=new WebSocket(tabs.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let seq=0;const pending=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(Error(m.error.message)):p.resolve(m.result)}};
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}))});
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
  await send('Page.enable');await send('Network.enable');await send('Network.setCacheDisabled',{cacheDisabled:true});
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');window.__qaLcp=null;window.__qaCls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())window.__qaLcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__qaCls+=e.value}).observe({type:'layout-shift',buffered:true});`});
  const results=[];
  for(const width of [320,390,1366]){
   await send('Page.bringToFront');
   await send('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:base+'/?step=a1'});
   for(let i=0;i<150;i++){if(await run("document.readyState==='complete' && !!document.querySelector('[data-screen=a1]')"))break;await pause(200)}
   await pause(3000);
   // Flush the compositor before collecting a desktop headless paint entry.
   await send('Page.captureScreenshot',{format:'png'});
   await pause(500);
   const row=await run(`(()=>{const n=performance.getEntriesByType('navigation')[0];return {lcp:window.__qaLcp,cls:window.__qaCls,ttfb:n?.responseStart,ready:!!document.querySelector('[data-screen=a1]')}})()`);
   row.width=width;row.checks={ready:row.ready,lcp:typeof row.lcp==='number'&&row.lcp<=2500,cls:typeof row.cls==='number'&&row.cls<=.1,ttfb:typeof row.ttfb==='number'&&row.ttfb<=800};
   results.push(row);console.log(JSON.stringify(row));
  }
  const values=results.flatMap(r=>Object.values(r.checks));
  const report={measured_at:new Date().toISOString(),base,method:'Unthrottled Edge lab navigation, browser cache disabled; one run per width. Not field performance, INP, or concurrent load.',thresholds:{lcp_ms:2500,cls:.1,ttfb_ms:800},results,score:100*values.filter(Boolean).length/values.length,complete:true};
  fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2));
 }finally{ws?.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
