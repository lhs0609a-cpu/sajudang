// Read the deployed site with synthetic input; stop before submitting payment.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'output/free-persuasion-20261012'),origin=process.argv[3]||'https://saju.megaload.co.kr';
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-persuasion-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
  '--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 let ws;
 try {
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(origin+'/api/backend/v1/chart',{method:'POST',headers:{'Content-Type':'application/json','Origin':origin},body:JSON.stringify(birth)});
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
   pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});
   ws.send(JSON.stringify({id,method,params}));
  });
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<150;i++){if(await run(expression))return;await pause(200)}throw Error('Timed out: '+label)};
  const shot=async name=>fs.writeFileSync(path.join(out,name),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await send('Page.enable');await send('Runtime.enable');let init;
  async function load(width,lens='pungun',rest=false){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern:'money',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern:'money',choice:'pay',choice3:'earn',...(rest?{choice5:'pause'}:{})}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('.free-reading-journey')",'free reading');
  }
  for(const width of [320,390,1366]){
   await load(width);
   await until("!!document.querySelector('.brief-recognition') && !!document.querySelector('.reading-paid-next button')",'new reading and continuation');
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   assert.ok(await run("!document.querySelector('#free-reading-choice').closest('details')"));
   assert.equal(await run("document.querySelectorAll('.reading-paid-answers li').length"),3);
   await run("document.querySelector('.free-portrait-reading').scrollIntoView()");await shot(`${width}-live-free.png`);
   await run("document.querySelector('.free-reading-workbench').open=true;document.querySelector('.workbench-exercise').open=true");
   assert.ok(await run("!!document.querySelector('[data-free-signature]')"));
   for(const [id,value,route] of [['criteria','unknown','unknown'],['criteria','no','clarify'],['criteria','yes','unknown'],['capacity','no','conditions'],['capacity','yes','unknown'],['result','no','try'],['result','yes','review']]){
    await run(`document.querySelector('input[name$="${id}"][value="${value}"]').click()`);
    assert.equal(await run("document.querySelector('[data-workbench-route]').dataset.workbenchRoute"),route);
   }
   await run("document.querySelector('input[name=signature-fit][value=different]').click()");
   assert.ok(await run("document.querySelector('[data-signature-turn]').hidden"));
   await run("document.querySelector('.workbench-note').open=true;document.querySelector('.workbench-actions button').click()");
   assert.equal(await run("JSON.parse(localStorage.getItem('sd.decision-workbench.v1')).fit"),'different');
   await send('Page.reload');await until("document.querySelector('[data-signature-response]')?.dataset.signatureResponse==='different'",'free saved fit');
   assert.equal(await run("document.querySelector('[data-workbench-route]').dataset.workbenchRoute"),'review');
   await run("document.querySelector('.free-reading-workbench').open=true;document.querySelector('.workbench-exercise').open=true;document.querySelector('.workbench-result').scrollIntoView()");
   await shot(`${width}-free-workbench.png`);
   assert.equal(await run("getComputedStyle(document.querySelector('.workbench-result h3')).color"),'rgb(38, 61, 53)');
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   await run("document.querySelectorAll('.workbench-actions button')[2].click();document.querySelector('.free-reading-workbench').open=false");
   const question=await run("document.querySelector('.reading-paid-next h3').textContent");
   await run("document.querySelector('.reading-paid-next').scrollIntoView()");await shot(`${width}-live-continuation.png`);
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("!!document.querySelector('.checkout-reading-intent') && !!document.querySelector('.conversion-checkout .conversion-price')",'checkout preview');
   assert.equal(await run("JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"),question);
   // Checkout applies the selected character's speech style to the same question.
   const normalizeQuestion=text=>text
    .replace(/(?:받아들이겠소|받아들일까요)\?$/,'받아들일?')
    .replace(/(?:하겠소|할까요)\?$/,'?');
   assert.equal(normalizeQuestion(await run("document.querySelector('h1.conversion-title').textContent")),normalizeQuestion(question));
   assert.ok(await run("document.querySelector('.conversion-checkout .conversion-price').innerText.includes('원')"));
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   checks.push({width,freeSceneVisible:true,freeFiveRoutes:true,freeSaveRestore:true,freeFitChanges:true,threePaidAnswers:true,questionPreserved:true,priceShown:true,noOverflow:true});
  }
  await load(390,'pungun',true);
  assert.equal(await run("document.querySelectorAll('.reading-paid-next,.brief-recognition,.brief-action').length"),0);
  await load(390,'dongja');
  assert.equal(await run("document.querySelectorAll('.reading-paid-next').length"),0);
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'production-browser-checks.json'),JSON.stringify({checks,restNoUpsell:true,freeCharacterNoUpsell:true,errors,actualPaymentExecuted:false},null,2));
  console.log('Live free reading and checkout preview passed at 320, 390 and 1366px; rest/free boundaries passed.');
 } finally {if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
