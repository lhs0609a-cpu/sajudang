// Read the deployed site with synthetic input; stop before submitting payment.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'output/personal-synthesis-20261014/browser'),origin=process.argv[3]||'https://saju.megaload.co.kr';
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
  const screenshotFiles=[];
  const shot=async name=>{
   if(process.env.SJD_SKIP_SCREENSHOTS==='1'||(process.env.SJD_SCREENSHOT_WIDTH&&!name.startsWith(process.env.SJD_SCREENSHOT_WIDTH+'-')))return;
   fs.writeFileSync(path.join(out,name),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
   screenshotFiles.push(name);
  };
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
  const lower=()=>run("Object.fromEntries([...document.querySelectorAll('[data-story-section]')].map(x=>[x.dataset.storySection,x.innerText]))");
  for(const width of (process.argv[4]?[Number(process.argv[4])]:[320,390,1366])){
   currentMbti='INFP';await load(width);
   await until("document.querySelectorAll('[data-story-section]').length===6",'all lower chapters loaded');
   await run("document.querySelectorAll('.self-knowledge-note button')[1].click()");
   assert.equal(await run("document.querySelectorAll('.self-story-possibility').length"),10);
   assert.equal(await run("document.querySelectorAll('.free-reading-supplement,.reading-comparison-table,.reading-additional-cases,.free-reading-workbench').length"),0);
   assert.ok(await run("document.querySelector('#free-mbti').innerText.includes('INFP')"));
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('.first-reading-preview-card').length===3",'first cards');
   assert.ok(await run("[...document.querySelectorAll('.first-reading-preview-card')].every(x=>x.innerText.includes('INFP'))"));
   const firstTexts=await run("[...document.querySelectorAll('.first-reading-preview-card')].map(x=>x.innerText)");
   assert.equal(await run("getComputedStyle(document.querySelector('.first-reading-teaser p')).fontWeight"),'400');
   await shot(`${width}-first-mbti.png`);
   await run("document.querySelectorAll('.self-answer-options button')[0].click()");
   await run("document.querySelector('.teaser-answer-link').click()");
   await until("!!document.querySelector('.self-followup-options')",'reason choices');
   await run("document.querySelectorAll('.self-followup-options button')[0].click()");
   await until("document.querySelector('[data-whole-self]')?.dataset.storyChoice==='a'",'reason A reaches all chapters');
   assert.equal(await run("document.querySelector('[data-integrated-self]')?.dataset.integratedSelf"),'integrated-v3');
   const a=await lower();
   assert.ok(!a.value.includes('덜 준비된 모습을 보이고 싶지 않은 마음'));
   assert.ok(a.value.includes('평가받는 나보다 다듬어야 할 대상'));
   assert.equal(await run("document.querySelectorAll('.self-reading-opening').length"),0);
   await run("document.querySelectorAll('.self-followup-options button')[1].click()");
   await until("document.querySelector('[data-whole-self]')?.dataset.storyChoice==='b'",'reason B reaches all chapters');
   const b=await lower();
   await until("!!document.querySelector('.reading-paid-next')",'selected preview refreshed');
   assert.equal(await run("getComputedStyle(document.querySelector('#free-perspective h2')).color"),'rgb(35, 58, 45)');
   assert.ok(await run("!document.querySelector('.reading-answer-preview').innerText.includes('실제로 겪은 일인지 확인한 진단')"));
   for(const key of ['value','loop','relationship','strength','mbti','period'])assert.notEqual(a[key],b[key],key+' must reflect answer');
   await run("document.querySelector('#free-perspective').scrollIntoView({block:'start'})");
   await pause(250);await shot(`${width}-relationship-infp.png`);
   const firstQuestion=await run("document.querySelector('[data-personal-next] h3').textContent");
   await run("(()=>{const x=document.querySelector('#self-mbti');x.value='ESTJ';x.dispatchEvent(new Event('change',{bubbles:true}));})()");
   await until("document.querySelector('#free-mbti')?.innerText.includes('ESTJ') && document.querySelector('[data-whole-self]')?.dataset.storyChoice==='b'",'MBTI changed with answer preserved');
   const changed=await lower();
   for(const key of ['loop','relationship','strength','mbti'])assert.notEqual(changed[key],b[key],key+' must reflect MBTI');
   assert.ok(await run("!document.querySelector('[data-whole-self]').innerText.includes('INFP')"));
   await run("document.querySelector('#free-perspective').scrollIntoView({block:'start'})");
   await pause(250);await shot(`${width}-relationship-estj.png`);
   await until("!!document.querySelector('.reading-paid-next')",'MBTI preview refreshed');
   const q=await run("document.querySelector('.reading-paid-next h3').textContent");
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("!!document.querySelector('.checkout-self-reflection') && !!document.querySelector('.conversion-price')",'personal reflection reaches checkout');
   const checkoutText=await run("document.querySelector('.checkout-self-reflection').innerText");
   assert.ok(checkoutText.includes(firstQuestion),JSON.stringify({firstQuestion,checkoutText,intent:await run("JSON.parse(sessionStorage.getItem('sd.reading-intent'))")}));
   assert.ok(await run("document.querySelector('.checkout-self-reflection').innerText.includes('ESTJ')"));
   assert.equal(await run("JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"),q);
   await until("[...document.querySelectorAll('#checkout-terms button')].some(x=>x.textContent.includes('원 결제하기')&&!x.disabled)",'payment button ready');
   await shot(`${width}-checkout.png`);
   currentMbti='ESTJ';await load(width);
   await until("document.querySelector('[data-whole-self]')?.dataset.storyChoice==='b'",'restored whole reading');
   await run("document.querySelectorAll('.self-answer-options button')[2].click()");
   await until("document.querySelector('[data-whole-self]')?.dataset.storyChoice==='rejected' && !document.querySelector('.reading-paid-next')",'rejection across all chapters');
   assert.equal(await run("document.querySelectorAll('.self-story-reading,.self-mbti-connection,.self-period-personal').length"),0);
   await send('Page.navigate',{url:origin+'/report/pungun?tab=c2#free-perspective'});
   await until("document.activeElement?.id==='free-perspective'",'report uses new lower chapter');
   assert.equal(await run("document.querySelectorAll('.reading-comparison-table,.reading-additional-cases').length"),0);
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   checks.push({width,firstTexts,allSixChaptersChange:true,mbtiChangesFourChapters:true,oldTablesRemoved:true,firstMbti:true,answerPersists:true,rejectionPropagates:true,checkoutReflection:true,paymentButtonReady:true,noOverflow:true,reasonA:a,reasonB:b});
  }
  await load(390);
  await send('Page.navigate',{url:origin+'/?step=a4'});
  await until("!!document.querySelector('#birth-hour')",'birth hour page');
  await run("[...document.querySelectorAll('button')].find(x=>x.textContent.includes('시간을 모르겠습니다')).click()");
  await until("location.search.includes('a4b') && document.querySelectorAll('.entry-axis-grid button').length===16",'normal flow asks MBTI');
  await run("document.querySelector('.entry-skip').click()");
  await until("location.search.includes('a6') || location.search.includes('a7')",'unknown MBTI allowed');
  assert.equal(await run("JSON.parse(localStorage.getItem('sajudang-session')).state.axis4"),null);
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'integrated-self-browser.json'),JSON.stringify({origin,checks,errors,screenshotsCaptured:screenshotFiles.length>0,screenshotFiles,integratedSelf:true,normalFlowAsksMbti:true,unknownMbtiAllowed:true,actualPaymentExecuted:false},null,2));
  console.log('Whole reading, MBTI, all lower chapters, rejection, entry and checkout passed at '+checks.length+' widths.');
 } finally {if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
