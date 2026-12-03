// Inspect the saved, local review in a real browser at desktop/mobile sizes.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'output/paid-value-20261012');
const count=Number(process.argv[3]||33);
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
  '--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=24259',
  `--user-data-dir=${path.join(os.tmpdir(),'sjd-editorial-'+Date.now())}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  let ws;
  try{
    let tabs;
    for(let i=0;i<100;i++){
      try{tabs=await(await fetch('http://127.0.0.1:24259/json')).json();if(tabs.some(t=>t.type==='page'))break;}catch{}
      await pause(100);
    }
    assert.ok(tabs?.some(t=>t.type==='page'),'Browser did not start');
    ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
    let seq=0;const pending=new Map();
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result);}};
    const send=(method,params={})=>new Promise((resolve,reject)=>{
      const id=++seq,timer=setTimeout(()=>reject(Error(method+' timeout')),60000);
      pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r);},reject:e=>{clearTimeout(timer);reject(e);}});
      ws.send(JSON.stringify({id,method,params}));
    });
    const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
    await send('Page.enable');
    await send('Page.navigate',{url:'file:///'+path.join(out,'review.html').replaceAll('\\','/')});
    for(let i=0;i<100;i++){if(await run(`document.querySelectorAll("body > details").length===${count}`))break;await pause(100);}
    assert.equal(await run('document.querySelectorAll("body > details").length'),count);
    // The responsive check inspects the first pair; keep the other long reports
    // in the saved artifact, without asking the compositor to paint all of them.
    await run('document.querySelectorAll("body > details").forEach((el,i)=>{if(i)el.remove()})');
    const results=[];
    for(const width of [1366,390,320]){
      await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<500});
      await run('document.querySelector("body > details").open=true');
      // On mobile inspect the new reading first, without changing the saved artifact.
      await run(`document.querySelectorAll('.pair article:first-child').forEach(a=>a.style.display=${width<500?"'none'":"''"})`);
      await pause(100);
      const overflow=await run('document.documentElement.scrollWidth>innerWidth+1');
      assert.equal(overflow,false,`Horizontal overflow at ${width}px`);
      const articles=await run('document.querySelectorAll("body > details:first-of-type .pair article").length');
      assert.equal(articles,2);
      const shot=await send('Page.captureScreenshot',{format:'png'});
      fs.writeFileSync(path.join(out,`review-${width}.png`),Buffer.from(shot.data,'base64'));
      await run('document.querySelector("body > details:first-of-type .pair article:last-child .paid-decision-brief").scrollIntoView()');
      fs.writeFileSync(path.join(out,`paid-answer-${width}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
      for(const [name,selector] of [['resolution','.paid-resolution'],['timeline','[aria-label="연령별 대운 비교"]']]){
        const target='body > details:first-of-type .pair article:last-child '+selector;
        if(await run(`!!document.querySelector(${JSON.stringify(target)})`)){
          await run(`document.querySelector(${JSON.stringify(target)}).scrollIntoView()`);
          assert.equal(await run('document.documentElement.scrollWidth>innerWidth+1'),false,`${name} overflow at ${width}px`);
          fs.writeFileSync(path.join(out,`${name}-${width}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
        }
      }
      await run('window.scrollTo(0,0)');
      results.push({width,overflow,comparisons:count});
    }
    fs.writeFileSync(path.join(out,'browser-check.json'),JSON.stringify(results,null,2));
    console.log(JSON.stringify(results));
  }finally{if(ws)ws.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
