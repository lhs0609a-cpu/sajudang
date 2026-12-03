// Render real compiled pages with synthetic paid report fixtures intercepted only
// in this browser. Live API entitlement is never changed.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const origin=process.argv[2],out=path.resolve(process.argv[3]||'output/decision-workbench-20261012');
const fixture=JSON.parse(fs.readFileSync(path.join(out,'paid-fixture.json'),'utf8'));
fs.mkdirSync(out,{recursive:true});
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-workbench-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{let ws;try{
 for(let i=0;i<100&&!fs.existsSync(path.join(profile,'DevToolsActivePort'));i++)await pause(100);
 const port=fs.readFileSync(path.join(profile,'DevToolsActivePort'),'utf8').split('\n')[0];
 const tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
 await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});let seq=0,paid=true;const pending=new Map(),errors=[],checks=[],sent=[];
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq,t=setTimeout(()=>reject(Error(method+' timeout')),60000);pending.set(id,{resolve:r=>{clearTimeout(t);resolve(r)},reject});ws.send(JSON.stringify({id,method,params}))});
 ws.onmessage=async e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);
  if(m.method==='Fetch.requestPaused'){const {request,requestId}=m.params;try{
   if(new URL(request.url).pathname==='/api/backend/v1/report')await send('Fetch.fulfillRequest',{requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify(paid?fixture.report:fixture.free)).toString('base64')});
   else{if(request.postData)sent.push(request.postData);await send('Fetch.continueRequest',{requestId});}
  }catch(e){errors.push(String(e))}}
 };
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
 const until=async(e,label)=>{for(let i=0;i<250;i++){if(await run(e))return;await pause(200)}throw Error(label+' '+await run('document.body.innerText.slice(0,1300)'))};
 const click=async(id,value)=>run(`document.querySelector('[data-decision-workbench] input[name$="${id}"][value="${value}"]').click()`);
 const route=()=>run("document.querySelector('[data-workbench-route]')?.dataset.workbenchRoute");
 await send('Page.enable');await send('Runtime.enable');await send('Fetch.enable',{patterns:[{urlPattern:origin+'/api/backend/*'}]});
 await send('Browser.setDownloadBehavior',{behavior:'deny'});
 const state={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,chartId:'qa-workbench',features:fixture.features,sessionId:crypto.randomUUID(),cur:'pungun',concern:'money',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'one',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,topicPick:{chartId:'qa-workbench',lensId:'pungun',concern:'money',...fixture.topic}};
 await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`});
 for(const width of [320,390,1366]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
  await send('Page.navigate',{url:origin+'/report/pungun?tab=c2&chapter=concern_pattern'});await until("!!document.querySelector('[data-decision-workbench]')",'paid workbench');
  assert.equal(await run("getComputedStyle(document.querySelector('.decision-workbench fieldset label')).color"),'rgb(38, 61, 53)');
  assert.equal(await run("getComputedStyle(document.querySelector('.decision-workbench summary')).color"),'rgb(38, 61, 53)');
  if(fixture.report.decision_workbench.reading){
   await run("if(document.querySelector('.workbench-depth'))document.querySelector('.workbench-depth').open=true");
   assert.equal(await run("document.querySelector('[data-natal-depth] h3').textContent"),fixture.report.decision_workbench.reading.sections[0].title);
   assert.ok(await run("document.querySelector('[data-natal-depth]').textContent.includes('지장간')"));
   await run("document.querySelector('[data-natal-depth] details').open=true;document.querySelector('[data-natal-depth]').scrollIntoView()");
   const depth=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(path.join(out,width+'-natal-depth.png'),Buffer.from(depth.data,'base64'));
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth+1'));
   await run("document.querySelector('[data-natal-depth] details').open=false");
   await run("if(document.querySelector('.workbench-depth'))document.querySelector('.workbench-depth').open=false");
  }
  await run("if(document.querySelector('.workbench-exercise'))document.querySelector('.workbench-exercise').open=true");
  await run("document.querySelectorAll('.workbench-actions button')[2].click()");
  assert.equal(await route(),undefined);
  await click('criteria','unknown');assert.equal(await route(),'unknown');
  await click('criteria','no');assert.equal(await route(),'clarify');
  await click('criteria','yes');await click('capacity','no');assert.equal(await route(),'conditions');
  await click('capacity','yes');await click('result','no');assert.equal(await route(),'try');
  await click('result','yes');assert.equal(await route(),'review');
  await click('criteria','unknown');assert.equal(await route(),'unknown');
  await click('criteria','yes');assert.equal(await route(),'review');
  if(fixture.report.decision_workbench.signature){
   assert.equal(await run("document.querySelector('[data-signature-reading] h2').textContent"),fixture.report.decision_workbench.signature.title);
   for(const fit of ['close','part','different']){
    await run(`document.querySelector('input[name="signature-fit"][value="${fit}"]').click()`);
    assert.equal(await run("document.querySelector('[data-signature-response]').dataset.signatureResponse"),fit);
   }
   assert.equal(await run("document.querySelector('[data-signature-turn]').hidden"),true);
   assert.equal(await run("document.querySelectorAll('.signature-application').length"),0);
  }
  await run("document.querySelector('.workbench-note').open=true;const e=document.querySelector('.workbench-note textarea');Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(e,'PRIVATE_QA_FACT_실제평가일확인');e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));");
  await run("document.querySelector('.workbench-actions button').click()");
  assert.ok(await run("JSON.parse(localStorage.getItem('sd.decision-workbench.v1')).facts.includes('PRIVATE_QA_FACT')"));
  await send('Page.reload');await until("document.querySelector('[data-workbench-route]')?.dataset.workbenchRoute==='review'",'restored route');
  await run("if(document.querySelector('.workbench-exercise'))document.querySelector('.workbench-exercise').open=true");
  if(fixture.report.decision_workbench.signature)assert.equal(await run("document.querySelector('[data-signature-response]').dataset.signatureResponse"),'different');
  assert.ok(await run("document.querySelector('.workbench-note textarea').value.includes('PRIVATE_QA_FACT')"));
  await run("window.__downloadText='';const original=URL.createObjectURL;URL.createObjectURL=blob=>{blob.text().then(text=>window.__downloadText=text);return original(blob)};document.querySelector('.workbench-note').open=true;document.querySelectorAll('.workbench-actions button')[1].click()");
  await until("window.__downloadText?.includes('PRIVATE_QA_FACT')",'download contains selected facts');
  assert.ok(await run("window.__downloadText.includes('현재 판단:') && window.__downloadText.includes('판단을 바꿀 조건:')"));
  if(fixture.report.decision_workbench.signature){
   assert.ok(await run("window.__downloadText.includes('처음 제안한 성향 해석과 행동 조언은 보류합니다.')"));
   assert.ok(await run(`!window.__downloadText.includes(${JSON.stringify(fixture.report.decision_workbench.signature.turn)})`));
   await run("document.querySelector('.signature-alternative').scrollIntoView({block:'start'})");
   fs.writeFileSync(path.join(out,width+'-signature-different.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
   await run("document.querySelector('input[name=signature-fit][value=close]').click()");
  }
  await run("document.querySelector('[data-decision-workbench]').scrollIntoView({block:'start'})");
  assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
  fs.writeFileSync(path.join(out,`${width}-workbench.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await run("document.querySelector('.workbench-result').scrollIntoView({block:'start'})");
  fs.writeFileSync(path.join(out,`${width}-decision.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await run("document.querySelector('.workbench-note').open=true;document.querySelectorAll('.workbench-actions button')[2].click()");
  assert.equal(await run("localStorage.getItem('sd.decision-workbench.v1')"),null);
  await run("window.__storageSet=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='sd.decision-workbench.v1')throw new DOMException('Blocked','SecurityError');return window.__storageSet.call(this,k,v)};document.querySelector('.workbench-actions button').click()");
  assert.ok(await run("document.querySelector('[data-decision-workbench] [role=status]').textContent.includes('저장 공간')"));
  await run("Storage.prototype.setItem=window.__storageSet");
  checks.push({width,allFiveRoutes:true,unknownRespected:true,saveRestore:true,downloadContent:true,clear:true,blockedStorageFallback:true,noOverflow:true});
 }
 paid=false;await send('Page.reload');await until("JSON.parse(localStorage.getItem('sajudang-session')).state.tier==='free' && !!document.querySelector('.brief-recognition')",'free report');assert.equal(await run("document.querySelectorAll('[data-decision-workbench]').length"),fixture.free.free_workbench?1:0);
 assert.ok(sent.every(body=>!body.includes('PRIVATE_QA_FACT')),'Private facts must not leave the browser');assert.equal(errors.length,0,JSON.stringify(errors));
 fs.writeFileSync(path.join(out,'workbench-browser-checks.json'),JSON.stringify({origin,checks,freeWorkbenchMatchesResponse:true,noMemoNetworkTransmission:true,paidResponseSource:'Synthetic engine fixture intercepted in the test browser only',errors,actualPaymentExecuted:false},null,2));console.log('Paid decision branches, save/restore/delete, private notes, free boundary and 320/390/1366 layout passed.');
 }finally{if(ws)ws.close();browser.kill()}})().catch(e=>{console.error(e);process.exitCode=1});
