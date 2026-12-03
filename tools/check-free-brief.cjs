const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {spawn} = require('node:child_process');
const out = path.resolve(process.argv[2] || 'output/free-reading-improvement-20261012');
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'sjd-free-brief-'));
const browser = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', [
  '--headless=new', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank',
], {windowsHide:true, stdio:'ignore'});
const pause = ms => new Promise(r => setTimeout(r,ms));
(async()=>{
  let ws;
  try {
    const portFile = path.join(profile,'DevToolsActivePort');
    for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
    const port=fs.readFileSync(portFile,'utf8').split('\n')[0];
    const tabs=await (await fetch(`http://127.0.0.1:${port}/json`)).json();
    ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
    await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
    let seq=0;const pending=new Map();
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}};
    const send=(method,params={})=>new Promise((resolve,reject)=>{
      const id=++seq,timer=setTimeout(()=>reject(Error(method+' timeout')),20000);
      pending.set(id,{resolve:v=>{clearTimeout(timer);resolve(v)},reject:e=>{clearTimeout(timer);reject(e)}});
      ws.send(JSON.stringify({id,method,params}));
    });
    const run=async expression=>{const v=await send('Runtime.evaluate',{expression,returnByValue:true});assert.ok(!v.exceptionDetails);return v.result.value};
    await send('Page.enable');
    await send('Page.navigate',{url:pathToFileURL(path.join(out,'review.html')).href});
    for(let i=0;i<100;i++){if(await run("!!document.querySelector('[data-free-decision-brief]')"))break;await pause(100)}
    const checks=[];
    for(const width of [320,390,1280]){
      await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false});
      for(let sample=0;sample<4;sample++){
        await run(`document.querySelector('#sample').value=${sample};document.querySelector('#sample').dispatchEvent(new Event('change'))`);
        const result=await run(`({overflow:document.documentElement.scrollWidth>innerWidth,briefs:document.querySelectorAll('[data-free-decision-brief]').length,action:!!document.querySelector('.brief-action'),title:document.querySelector('.free-decision-brief h2').textContent})`);
        assert.equal(result.overflow,false,`${width}/${sample} overflow`);
        assert.equal(result.briefs,1);assert.equal(result.action,sample!==3);
        if(sample!==3){
          await run("document.querySelector('.free-decision-brief details').open=true");
          assert.equal(await run("document.querySelector('.free-decision-brief details').open"),true);
        }
        checks.push({width,sample,...result});
      }
    }
    await send('Emulation.setDeviceMetricsOverride',{width:390,height:1100,deviceScaleFactor:1,mobile:false});
    await run("document.querySelector('#sample').value=0;document.querySelector('#sample').dispatchEvent(new Event('change'));document.querySelector('.free-decision-brief').scrollIntoView()");
    const shot=await send('Page.captureScreenshot',{format:'png'});
    fs.writeFileSync(path.join(out,'mobile.png'),Buffer.from(shot.data,'base64'));
    fs.writeFileSync(path.join(out,'browser-checks.json'),JSON.stringify(checks,null,2));
    console.log(`${checks.length} viewport/sample checks passed; mobile screenshot saved.`);
  } finally {if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
