const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const out=path.resolve('output/reading-rerun-20261019-seed20261020');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-report-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{let ws;try{
 const portFile=path.join(profile,'DevToolsActivePort');for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
 const port=fs.readFileSync(portFile,'utf8').split('\n')[0];const tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();
 ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
 let seq=0;const pending=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result)}};
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;const timer=setTimeout(()=>reject(Error(method+' timeout')),20000);pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}));});
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});assert.ok(!r.exceptionDetails);return r.result.value};
 await send('Page.enable');await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:1400,height:1050,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:pathToFileURL(path.join(out,'report.html')).href});
 for(let i=0;i<100;i++){if(await run("document.querySelectorAll('tbody tr').length===3"))break;await pause(100)}
 assert.equal(await run("document.querySelectorAll('tbody tr').length"),3);
 assert.ok((await run("document.getElementById('calc-result').textContent")).includes('518.4'));
 await run("document.querySelectorAll('input').forEach(x=>x.value='100');calc()");assert.ok((await run("document.getElementById('calc-result').textContent")).includes('10000.0'));
 await run("document.getElementById('r0').value='0';calc()");assert.ok((await run("document.getElementById('calc-result').textContent")).includes('0.0'));
 await run("[10.8,60,80].forEach((v,i)=>document.getElementById('r'+i).value=v);calc()");
 const links=await run("Array.from(document.querySelectorAll('a')).map(a=>a.getAttribute('href'))");for(const link of links)assert.ok(fs.existsSync(path.join(out,link)),link);
 fs.writeFileSync(path.join(out,'report-preview.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
 await send('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:true});assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
 fs.writeFileSync(path.join(out,'report-validation.json'),JSON.stringify({scenarioRows:3,baselineExpected:518.4,allRates100Expected:10000,zeroRateExpected:0,localLinksChecked:links.length,mobileNoOverflow:true},null,2));console.log('Implementation report, links, and mobile layout passed.');
}finally{if(ws)ws.close();browser.kill()}})().catch(e=>{console.error(e);process.exitCode=1});
