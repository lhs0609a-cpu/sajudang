// Offline content review: actual server-rendered reports, no external requests.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const out=path.resolve('output/free-consultation-20261004');
const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const port=24246;
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
  '--headless=new','--no-first-run',`--remote-debugging-port=${port}`,
  `--user-data-dir=${path.join(os.tmpdir(),'sjd-free-consultation-'+Date.now())}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
(async()=>{
  let ws;const errors=[],rows=[];
  try {
    let tabs;
    for(let i=0;i<100;i++){
      try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break;}catch{}
      await pause(150);
    }
    ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject});
    let sequence=0;const pending=new Map();
    const send=(method,params={})=>new Promise((resolve,reject)=>{
      const id=++sequence,timer=setTimeout(()=>reject(Error(method+' timeout')),30000);
      pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});
      ws.send(JSON.stringify({id,method,params}));
    });
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails)};
    const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
    await send('Page.enable');await send('Runtime.enable');
    await send('Page.navigate',{url:pathToFileURL(path.join(out,'review.html')).href});
    for(let i=0;i<60;i++){if(await run("document.querySelectorAll('#reading article').length===3"))break;await pause(100)}
    assert.equal(await run("document.querySelectorAll('#lens option').length"),20);
    for(const width of [390,1366]){
      await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width===390});
      for(const concern of ['work','money','love','people','health','dir','real_estate']){
        await run(`c.value=${JSON.stringify(concern)};c.dispatchEvent(new Event('change'));`);
        for(const lens of ['pungun','yeondam','dongja']){
          await run(`l.value=${JSON.stringify(lens)};l.dispatchEvent(new Event('change'));`);
          assert.equal(await run("document.querySelectorAll('#reading article').length"),3);
          assert.equal(await run('document.documentElement.scrollWidth<=innerWidth'),true,concern+' '+lens+' overflow');
          rows.push({width,concern,lens,chapters:3,overflow:false});
        }
      }
      await run("c.value='work';l.value='pungun';situations();document.querySelector('details.panel').open=false;document.querySelector('nav').scrollIntoView();");
      await pause(100);
      const shot=await send('Page.captureScreenshot',{format:'png'});
      fs.writeFileSync(path.join(out,`${width}-content-review.png`),Buffer.from(shot.data,'base64'));
    }
    assert.equal(errors.length,0);
    fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify({scope:'offline report gallery, not live application navigation',rows,errors},null,2));
    console.log(`Offline review: ${rows.length} viewport/content combinations checked; no overflow or JS errors.`);
    await send('Browser.close');
  } finally {ws?.close();browser.kill();}
})().catch(error=>{console.error(error);process.exitCode=1;browser.kill()});
