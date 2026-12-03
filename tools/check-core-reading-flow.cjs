// Local-only reading regression check. No payment requests.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const assert=require('node:assert/strict'),{spawn}=require('node:child_process');
const origin='http://127.0.0.1:3140',out=path.resolve('output/core-reading-improvements-20261019/reading95');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-reading95-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 let ws;
 try{
  fs.mkdirSync(out,{recursive:true});
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(origin+'/api/backend/v1/chart',{method:'POST',headers:{'Content-Type':'application/json',Origin:origin},body:JSON.stringify(birth),signal:AbortSignal.timeout(60000)});
  assert.ok(response.ok);const chart=await response.json();
  const portFile=path.join(profile,'DevToolsActivePort');
  for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
  const port=fs.readFileSync(portFile,'utf8').split('\n')[0];
  const tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let seq=0;const pending=new Map(),errors=[],checks=[];
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails)};
  const send=(method,params={})=>new Promise((resolve,reject)=>{
   const id=++seq,timer=setTimeout(()=>reject(Error(method+' timeout')),60000);
   pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}));
  });
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<240;i++){if(await run(expression))return;await pause(250)}fs.writeFileSync(path.join(out,'failure.json'),JSON.stringify({label,body:await run('document.body.innerText'),errors},null,2));throw Error('Timed out: '+label)};
  const shot=async name=>fs.writeFileSync(path.join(out,name),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await send('Page.enable');await send('Runtime.enable');
  const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:'pungun',concern:'money',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,topicPick:{chartId:chart.chart_id,lensId:'pungun',concern:'money',choice3:'keep'}};
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`if(!localStorage.getItem('sajudang-session'))localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`});
  for(const width of [320,390,1366]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('[data-complete-first-reading]').length===3 && !!document.querySelector('.self-recognition')",'first reading');
   assert.ok(await run("!!(document.querySelectorAll('.first-reading-preview-card')[2].compareDocumentPosition(document.querySelector('.self-recognition')) & Node.DOCUMENT_POSITION_FOLLOWING)"));
   assert.ok(await run("!document.querySelector('.first-reading-preview [data-self-tool] [data-reading-exposure] > p')"));
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   await shot(`${width}-first.png`);
   await run("document.querySelector('.first-reading-preview > .btn').click()");
   await until("!!document.querySelector('.free-reading-comparison')",'free comparison');
   assert.ok(await run("document.querySelector('#free-reading-reason').innerText.includes('같은 행동도 이유에 따라 다음 선택이 달라집니다')"));
   const before=await run("JSON.stringify(Object.entries(localStorage).filter(([k])=>k.startsWith('sd.self.'))) ");
   await run("document.querySelector('.free-reading-comparison > summary').click()");
   assert.ok(await run("document.querySelectorAll('.free-reading-comparison article').length>=4"));
   assert.equal(await run("JSON.stringify(Object.entries(localStorage).filter(([k])=>k.startsWith('sd.self.')))"),before);
   assert.ok(await run("!document.querySelector('[data-current-problem-form] button[aria-pressed=true]')"));
   await run("document.querySelector('.free-reading-comparison').scrollIntoView({block:'start'})");await shot(`${width}-free.png`);
   await run("document.querySelector('[data-current-problem-form] [role=group] button').click()");
   await until("document.querySelectorAll('[data-current-problem-form] [role=group]').length===2",'reasons');
   await run("document.querySelectorAll('[data-current-problem-form] [role=group]')[1].querySelector('button').click()");
   await until("!!document.querySelector('[data-current-problem-result=a]')",'answer');
   assert.ok(await run("!document.querySelector('.free-reading-comparison')"));
   const firstAnswer=await run("document.querySelector('[data-current-problem-result=a]').innerText");
   await send('Page.reload');await until("!!document.querySelector('[data-current-problem-result=a]')",'restore');
   assert.equal(await run("document.querySelector('[data-current-problem-result=a]').innerText"),firstAnswer);
   await run("document.querySelectorAll('[data-current-problem-form] [role=group]')[1].querySelectorAll('button')[1].click()");
   await until("!!document.querySelector('[data-current-problem-result=b]')",'change reason');
   assert.notEqual(await run("document.querySelector('[data-current-problem-result=b]').innerText"),firstAnswer);
   await run("document.querySelectorAll('[data-current-problem-form] [role=group]')[1].querySelectorAll('button')[2].click()");
   await until("!!document.querySelector('.free-reading-comparison')",'unknown remains readable');
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   await run("Array.from(document.querySelectorAll('[data-current-problem-form] button')).find(b=>b.textContent.includes('답 지우기')).click()");
   checks.push({width,questionAfterReading:true,noDuplicateScene:true,readWithoutAnswer:true,comparisonDoesNotSaveAnswer:true,restore:true,changeReason:true,unknownReadable:true,noOverflow:true});
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'browser-checks.json'),JSON.stringify({origin,checks,errors,actualPaymentExecuted:false},null,2));
  console.log(JSON.stringify(checks));
 }finally{if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
