const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const {pathToFileURL}=require('node:url');
const {spawn}=require('node:child_process');
const pause=ms=>new Promise(r=>setTimeout(r,ms));

(async()=>{
  const out=path.resolve('output/reading-journey-'+(process.env.READING_REVIEW_EDITION||'v5'));
  const edge=['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(p=>fs.existsSync(p));
  assert.ok(edge,'Edge must be installed to verify the exported review');
  const port=19522+Math.floor(Math.random()*200);
  const child=spawn(edge,['--headless=new','--disable-gpu','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-journey-review-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
  let ws;
  try{
    let pages;
    for(let n=0;n<80;n++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.some(p=>p.type==='page'))break;}catch{}await pause(150);}
    assert.ok(pages?.some(p=>p.type==='page'),'Browser debugging endpoint ready');
    ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
    let seq=0;const pending=new Map(),errors=[];
    ws.onmessage=event=>{const r=JSON.parse(event.data);if(r.method==='Runtime.exceptionThrown')errors.push(r.params.exceptionDetails.text);if(r.id){const p=pending.get(r.id);pending.delete(r.id);r.error?p.reject(r.error):p.resolve(r.result);}};
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;const timer=setTimeout(()=>{pending.delete(id);reject(new Error('Browser timeout: '+method));},30000);pending.set(id,{resolve:v=>{clearTimeout(timer);resolve(v)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}));});
    const evaluate=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
    await send('Page.enable');await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    await send('Page.navigate',{url:pathToFileURL(path.join(out,'review.html')).href});
    for(let n=0;n<80;n++){if(await evaluate('Boolean(window.reviewReady)'))break;await pause(100);}
    assert.equal(await evaluate('Boolean(window.reviewReady)'),true);
    const checked=await evaluate(`(()=>{const data=JSON.parse(document.getElementById('data').textContent),seen=[];for(const row of data){document.getElementById('lens').value=row.lens;document.getElementById('birth').value=row.case;document.getElementById('lens').dispatchEvent(new Event('change'));const summary=row.cuts.find(c=>c.id==='spine_depth');if(document.getElementById('headline').textContent!==summary.summary)throw Error('Incorrect summary');if(document.querySelectorAll('#reading>article').length!==row.cuts.length)throw Error('Missing chapter');if(document.querySelectorAll('#chapters>button').length!==row.cuts.length)throw Error('Missing navigation');seen.push(row.lens+':'+row.case);}return seen.length;})()`);
    assert.equal(checked,80);
    await evaluate("document.getElementById('lens').selectedIndex=0;document.getElementById('birth').selectedIndex=0;document.getElementById('lens').dispatchEvent(new Event('change'));document.fonts.ready");
    assert.equal(await evaluate('document.documentElement.scrollWidth<=window.innerWidth'),true,'Desktop horizontal overflow');
    let shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
    fs.writeFileSync(path.join(out,'desktop.png'),Buffer.from(shot.data,'base64'));
    await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
    await evaluate('new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
    assert.equal(await evaluate('document.documentElement.scrollWidth<=window.innerWidth'),true,'Mobile horizontal overflow');
    shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width:390,height:1800,scale:1}});
    fs.writeFileSync(path.join(out,'mobile.png'),Buffer.from(shot.data,'base64'));
    if(fs.existsSync(path.join(out,'before-after.html'))){
      await send('Page.navigate',{url:pathToFileURL(path.join(out,'before-after.html')).href});
      for(let n=0;n<80;n++){if(await evaluate("Boolean(document.querySelector('#after p'))"))break;await pause(100);}
      assert.equal(await evaluate("JSON.parse(document.getElementById('data').textContent).length"),80);
      for(const width of [390,1440]){
        await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width===390});
        await evaluate('document.fonts.ready');
        assert.equal(await evaluate('document.documentElement.scrollWidth<=window.innerWidth'),true,'Comparison horizontal overflow');
        const compare=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
        fs.writeFileSync(path.join(out,`comparison-${width}.png`),Buffer.from(compare.data,'base64'));
      }
    }
    assert.deepEqual(errors,[]);
    const result={checked_reports:checked,desktop:'1440×1000',mobile:'390×844',horizontal_overflow:false,javascript_errors:errors};
    fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify(result,null,2));
    console.log(JSON.stringify(result));
  }finally{if(ws)ws.close();child.kill();}
})().catch(error=>{console.error(error);process.exitCode=1;});
