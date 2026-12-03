// Read the deployed site with synthetic input; stop before submitting payment.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'output/first-reading-audit-20261013'),origin=process.argv[3]||'https://saju.megaload.co.kr';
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
  async function load(width,lens='pungun',rest=false,concern='money',topic={choice:'pay',choice3:'earn'}){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,...topic,...(rest?{choice5:'pause'}:{})}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`window.__focusCalls=[];const oldFocus=HTMLElement.prototype.focus;HTMLElement.prototype.focus=function(...args){window.__focusCalls.push({tag:this.tagName,id:this.id,at:performance.now()});return oldFocus.apply(this,args)};localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('.free-reading-journey')",'free reading');
  }
  fs.mkdirSync(out,{recursive:true});
  for(const width of [320,390,1366]){
   await load(width);
   await until("!!document.querySelector('[data-self-tool]')",'self knowledge loaded');
   await run("document.querySelectorAll('.self-knowledge-note button')[1].click()");
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('.self-answer-options button').length===4",'first reflection');
   await run("document.querySelectorAll('.self-answer-options button')[1].click()");
   assert.equal(await run("document.querySelectorAll('.self-answer-options button')[1].getAttribute('aria-pressed')"),'true');
   await shot(`${width}-first-self.png`);
   await run("document.querySelector('.teaser-answer-link').click()");
   await until("location.pathname==='/pay' && document.activeElement?.id==='free-reading-reason'",'first to free');
   await until("document.querySelectorAll('.self-answer-options button')[1]?.getAttribute('aria-pressed')==='true'",'answer continued');
   await pause(700);await shot(`${width}-free-self.png`);
   await run("document.querySelector('.free-practice-link').click()");
   await until("document.activeElement?.id==='self-knowledge-note'",'note anchor');
   await run("(()=>{const x=document.querySelector('.self-knowledge-note textarea');Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(x,'My response differs with close friends.');x.dispatchEvent(new Event('input',{bubbles:true}));})()");
   await run("document.querySelector('.self-knowledge-note button').click()");
   await send('Page.navigate',{url:origin+'/pay?step=d0#self-knowledge-note'});
   await until("document.querySelector('.self-knowledge-note textarea')?.value==='My response differs with close friends.'",'note restored');
   await shot(`${width}-my-record.png`);
   await run("document.querySelectorAll('.self-answer-options button')[2].click()");
   await until("!!document.querySelector('.self-rejected-reading') && !document.querySelector('.self-rejected-reading').open",'rejected interpretation collapsed');
   await until("!document.querySelector('.reading-paid-next')",'rejected interpretation not sold');
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("document.querySelectorAll('.self-answer-options button')[2]?.getAttribute('aria-pressed')==='true'",'rejection restored');
   assert.ok(await run("!!document.querySelector('.self-rejected-reading') && !document.querySelector('.self-rejected-reading').open"));
   await run("document.querySelectorAll('.self-answer-options button')[0].click()");
   await until("!!document.querySelector('#free-reading-reason') && !document.querySelector('.self-rejected-reading')",'changed answer restores reading');
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   await until("!!document.querySelector('.reading-paid-next button')",'fitting interpretation has optional paid continuation');
   const paidQuestion=await run("document.querySelector('.reading-paid-next h3').textContent");
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("!!document.querySelector('.checkout-reading-intent') && !!document.querySelector('.conversion-price')",'self knowledge checkout preview');
   assert.equal(await run("JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"),paidQuestion);
   await send('Page.navigate',{url:origin+'/report/pungun?tab=c2#self-knowledge-note'});
   await until("document.activeElement?.id==='self-knowledge-note' && document.querySelector('.self-knowledge-note textarea')?.value==='My response differs with close friends.'",'report note shared');
   await run("document.querySelectorAll('.self-knowledge-note button')[1].click()");
   assert.equal(await run("document.querySelector('.self-knowledge-note textarea').value"),'');
   checks.push({width,answerContinued:true,noteRestored:true,rejectionRespected:true,answerChangeWorks:true,reportNoteShared:true,clearWorks:true,noOverflow:true});
  }
  await load(390);
  await until("!!document.querySelector('[data-self-tool]')",'isolation baseline');
  await run("document.querySelectorAll('.self-answer-options button')[2].click()");
  const secondResponse=await fetch(origin+'/api/backend/v1/chart',{method:'POST',headers:{'Content-Type':'application/json','Origin':origin},body:JSON.stringify({...birth,year:1984,month:4,day:5})});
  assert.ok(secondResponse.ok);const other=await secondResponse.json();chart.chart_id=other.chart_id;chart.features=other.features;Object.assign(birth,{year:1984,month:4,day:5});
  await load(390);
  await until("!!document.querySelector('[data-self-tool]')",'other chart');
  assert.equal(await run("document.querySelectorAll('.self-answer-options button[aria-pressed=true]').length"),0);
  await run("Storage.prototype.setItem=function(){throw new DOMException('Blocked','SecurityError')};document.querySelector('.self-answer-options button').click()");
  assert.ok(await run("document.querySelector('.self-answer-options button').getAttribute('aria-pressed')==='true'"));
  await load(390,'pungun',true);
  assert.equal(await run("document.querySelectorAll('[data-self-tool]').length"),0);
  await load(390,'dongja');
  assert.equal(await run("document.querySelectorAll('[data-self-tool]').length"),0);
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'self-knowledge-browser.json'),JSON.stringify({origin,checks,errors,chartIsolation:true,blockedStorageHandled:true,restRespected:true,otherLensUnchanged:true,actualPaymentExecuted:false},null,2));
  console.log('Self recognition, first/free continuity, rejection, notes, restore and report view passed at 3 widths.');
 } finally {if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
