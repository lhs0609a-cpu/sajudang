// Read the deployed site with synthetic input; stop before submitting payment.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'output/recognition-20261015'),origin=process.argv[3]||'http://127.0.0.1:3127';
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
  const shot=async name=>process.env.SJD_SKIP_SCREENSHOTS==='1'?undefined:fs.writeFileSync(path.join(out,name),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await send('Page.enable');await send('Runtime.enable');let init;let currentMbti='INFP';
  async function load(width,lens='pungun',rest=false,concern='money',topic={choice:'pay',choice3:'earn'}){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,axis4:currentMbti,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,...topic,...(rest?{choice5:'pause'}:{})}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`window.__focusCalls=[];const oldFocus=HTMLElement.prototype.focus;HTMLElement.prototype.focus=function(...args){window.__focusCalls.push({tag:this.tagName,id:this.id,at:performance.now()});return oldFocus.apply(this,args)};localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('.free-reading-journey')",'free reading');
  }
  fs.mkdirSync(out,{recursive:true});


  for(const width of [320,390,1366]){
   await load(width);
   await until("!!document.querySelector('.self-answer-options')",'initial reading');
   await run("document.querySelectorAll('.self-knowledge-note button')[1].click()");
   await run("document.querySelectorAll('.self-answer-options button')[0].click()");
   await run("document.querySelector('#free-reading-choice .self-followup-options button').click()");
   await until("!!document.querySelector('.self-recognition-check')",'experience check');
   await run("document.querySelectorAll('.self-recognition-check [role=group] button')[0].click()");
   await until("!!document.querySelector('[data-recognition-outcome=eases]') && !!document.querySelector('.reading-paid-next')",'eased response');
   const eased=await run("document.querySelector('#free-loop').innerText");
   const easedQuestion=await run("document.querySelector('.reading-paid-next h3').innerText");
   await run("document.querySelector('.self-recognition-check').scrollIntoView({block:'start'})");
   await pause(200);await shot(`${width}-eases.png`);
   await run("document.querySelectorAll('.self-recognition-check [role=group] button')[1].click()");
   await until("!!document.querySelector('[data-recognition-outcome=persists]') && !!document.querySelector('.reading-paid-next')",'persistent response');
   const persistent=await run("document.querySelector('#free-loop').innerText");
   const persistentQuestion=await run("document.querySelector('.reading-paid-next h3').innerText");
   assert.notEqual(eased,persistent);assert.notEqual(easedQuestion,persistentQuestion);
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   assert.ok(await run("!!document.querySelector('#free-loop details.self-chapter-depth')"));
   await run("document.querySelector('#free-loop details.self-chapter-depth').open=true");
   assert.ok(await run("document.querySelector('#free-loop details.self-chapter-depth').innerText.length>60"));
   await run("document.querySelector('.reading-paid-next').scrollIntoView({block:'start'})");
   await pause(200);await shot(`${width}-paid-value.png`);
   await run("document.querySelector('.personal-reading-map:not(.self-recognition-check)').scrollIntoView({block:'start'})");
   await pause(200);await shot(`${width}-persists.png`);
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("!!document.querySelector('.checkout-self-reflection')",'checkout');
   assert.equal(await run("JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"),persistentQuestion);
   assert.equal(await run("JSON.parse(localStorage.getItem('sd.self.current:'+JSON.parse(localStorage.getItem('sajudang-session')).state.chartId)).recognition.outcome"),'persists');
   await load(width);
   await until("!!document.querySelector('[data-recognition-outcome=persists]')",'persisted check');
   await run("document.querySelectorAll('#free-reading-choice .self-followup-options button')[1].click()");
   await until("!document.querySelector('[data-recognition-outcome]')",'changing reason invalidates observation');
   await run("document.querySelectorAll('.self-recognition-check [role=group] button')[3].click()");
   await until("!!document.querySelector('[data-recognition-outcome=unknown]')",'unknown experience');
   await run("document.querySelectorAll('.self-answer-options button')[2].click()");
   await until("!document.querySelector('.self-recognition-check') && !document.querySelector('.reading-paid-next')",'rejection');
   checks.push({width,observedResponseChangesNarrative:true,changesPaidQuestion:true,checkoutKeepsObservedQuestion:true,persistsAcrossReload:true,newReasonClearsOldCheck:true,unknownSupported:true,rejectionClearsCheck:true,noOverflow:true});
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'browser-checks.json'),JSON.stringify({origin,checks,errors,actualPaymentExecuted:false},null,2));
  console.log(JSON.stringify(checks));
 } finally {if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
