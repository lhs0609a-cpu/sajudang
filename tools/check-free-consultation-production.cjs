// Verify live production using synthetic data. Never submit a purchase.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-free-consultation');
const out=path.resolve('output/free-consultation-20261004'),api='https://sajudang-api.fly.dev';
const origin='https://saju.megaload.co.kr',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24248,errors=[],checks=[];
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--no-first-run',`--remote-debugging-port=${port}`,
 `--user-data-dir=${path.join(os.tmpdir(),'sjd-free-app-'+Date.now())}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws,failRelay=false;
 try{
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(api+'/v1/chart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(birth)});
  assert.ok(response.ok);const chart=await response.json();
  let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break}catch{}await pause(100)}
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let sequence=0;const pending=new Map();
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence,timer=setTimeout(()=>reject(Error(method+' timeout')),60000);pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}))});
  ws.onmessage=async e=>{
   const m=JSON.parse(e.data);
   if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}
   if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);

  };
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<150;i++){if(await run(expression))return;await pause(200)}throw Error('Timed out: '+label)};
  await send('Page.enable');await send('Runtime.enable');
  let init;
  async function load(width,lens='pungun',rest=false,admin=false){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern:'work',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern:'work',choice:'org',choice2:'pay',choice3:'boss',choice4:rest?'overloaded':'ready',choice5:rest?'pause':'compare'}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'+(admin?'&admin=1':'')});
   await until("document.querySelectorAll('[data-free-chapter]').length===3",'free core');
   await until("!!document.querySelector('.free-reading-journey')",'next questions');
  }
  for(const width of [390,1366]){
   await load(width);
   assert.equal(await run('document.documentElement.scrollWidth<=innerWidth'),true);
   assert.ok(await run("document.querySelector('#free-core').innerText.includes('보상')"));
   await run("document.querySelector('.free-reading-index a[href=\"#free-period\"]').click()");
   await until("location.hash==='#free-period'",'period anchor');
   assert.ok(await run("[...document.querySelectorAll('#free-period h3')].some(h=>h.textContent.startsWith('현재 ')&&h.textContent.includes('2017년부터 2026년'))"));
   assert.ok(await run("[...document.querySelectorAll('#free-period h3')].some(h=>h.textContent.startsWith('다음 ')&&h.textContent.includes('2027년부터 2036년'))"));
   await run("document.querySelector('#free-core').scrollIntoView()");
   const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,`${width}-production-free.png`),Buffer.from(shot.data,'base64'));
   await until("!!document.querySelector('.nextseats .dz button')",'character suggestion');
   const previous=await run("JSON.parse(localStorage.getItem('sajudang-session')).state.cur");
   failRelay=false;await run("document.querySelector('.nextseats .dz button').click()");
   await until(`JSON.parse(localStorage.getItem('sajudang-session')).state.cur!==${JSON.stringify(previous)}`,'character change');
   await until("document.querySelectorAll('[data-free-chapter]').length===3",'destination reading');
   const preserved=await run("(()=>{const s=JSON.parse(localStorage.getItem('sajudang-session')).state;return s.topicPick.choice2==='pay'&&s.topicPick.lensId===s.cur})()");assert.ok(preserved);
   await load(width);
   await until("!!document.querySelector('.reading-paid-next button')",'real paid chapter');
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("location.search.includes('step=d1')",'price destination');
   assert.ok(await run("JSON.parse(sessionStorage.getItem('sd.reading-intent')).chapterId.length>0"));
   await until("!!document.querySelector('.checkout-reading-intent') && !!document.querySelector('.conversion-checkout .conversion-price')",'promised question and priced product');
   assert.ok(await run("document.querySelector('h1.conversion-title').textContent===JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"));
   assert.ok(await run("document.querySelector('.conversion-checkout .conversion-price').innerText.includes('원')"));
   await load(width,'pungun',true);
   assert.equal(await run("document.querySelectorAll('.reading-paid-next').length"),0);
   await load(width,'dongja');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next').length"),0);
   checks.push({width,noOverflow:true,freePeriod:true,characterKeepsAnswers:true,paidIntent:true,restNoUpsell:true,freeOnlyNoUpsell:true});
  }
  await load(1366,'pungun',false,true);
  await until("!!document.querySelector('[aria-label=\"풀이 검토 바로가기\"]')",'flow panel');
  assert.ok(await run("document.querySelector('[aria-label=\"풀이 검토 바로가기\"]').innerText.includes('20명')"));
  assert.ok(await run("[...document.querySelectorAll('.rail-review-shortcuts button')].every(b=>b.getBoundingClientRect().width>120&&b.getBoundingClientRect().height<90)"));
  const railShot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,'1366-production-flow-panel.png'),Buffer.from(railShot.data,'base64'));
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'production-browser-check.json'),JSON.stringify({scope:'live production website and API with synthetic birth; checkout navigation only, no purchase submitted',checks,flowPanel:true,errors},null,2));
  fs.rmSync(path.join(out,'production-browser-failure.json'),{force:true});
  console.log(JSON.stringify({checks,flowPanel:true,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'production-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill()});
