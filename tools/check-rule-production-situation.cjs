// Exercise compiled Next pages through browser interception. No web server is
// launched. Files stay in the build/public roots; API uses loopback review data.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-free-consultation');
const out=path.resolve('output/rule-readings-20261004/situation'),api='https://sajudang-api.fly.dev';
const origin='https://saju.megaload.co.kr',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24252,errors=[],checks=[],requests=[];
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
   if(m.method==='Network.requestWillBeSent'&&m.params.request.postData){try{requests.push({url:m.params.request.url,body:JSON.parse(m.params.request.postData)})}catch{}}
   if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);

  };
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<150;i++){if(await run(expression))return;await pause(200)}throw Error('Timed out: '+label)};
  await send('Network.enable');await send('Page.enable');await send('Runtime.enable');
  let init;
  async function load(width,lens='pungun',rest=false,admin=false,concern='money'){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,choice4:rest?'overloaded':'ready',choice5:rest?'pause':'compare'}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'+(admin?'&admin=1':'')});
   await until("document.querySelectorAll('[data-free-chapter]').length===3",'free core');
   await until("!!document.querySelector('.free-reading-journey')",'next questions');
  }
  if(process.env.CHECK_FRESH_ONLY){const previous=JSON.parse(fs.readFileSync(path.join(out,'production-browser-failure.json'),'utf8'));assert.equal(previous.checks.length,14);assert.equal(previous.errors.length,0);checks.push(...previous.checks);}
  for(const width of (process.env.CHECK_FRESH_ONLY?[]:[390,1366])){
   await load(width);
   await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});init=null;
   for(let i=0;i<7;i++){
    await send('Page.navigate',{url:origin+'/?step=a5'});
    await until("document.querySelectorAll('.entry-concern').length===7",'concern choices');
    const concernLabel=await run(`document.querySelectorAll('.entry-concern b')[${i}].textContent`);
    await run(`document.querySelectorAll('.entry-concern')[${i}].click()`);
    await until("location.search.includes('a5b')&&!!document.querySelector('.entry-situation .og button')",'immediate detail questions');
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    const label=await run("document.querySelector('.entry-situation .og button').innerText");
    await run("document.querySelector('.entry-situation .og button').click()");
    if(i===1){fs.writeFileSync(path.join(out,`${width}-detail-questions.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'))}
    requests.length=0;
    await run("document.querySelector('.entry-situation button.btn').click()");
    await until("location.search.includes('a7')&&!!document.querySelector('.first-reading-preview')",'personal first reading');
    const chosen=await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick");
    assert.ok(chosen.choice);
    assert.ok(requests.some(r=>r.url.endsWith('/hook')&&r.body.topic?.choice===chosen.choice&&r.body.concern===chosen.concern));
    assert.ok(await run(`document.querySelector('.first-reading-preview').innerText.includes(${JSON.stringify(label)})`));
    await run("document.querySelector('.first-reading-preview>a.btn').click()");
    await until("!!document.querySelector('[data-teaser-payoff=free]')",'free personalized answer');
    assert.ok(requests.some(r=>r.url.endsWith('/report')&&r.body.extras?.topic?.choice===chosen.choice&&r.body.concern===chosen.concern));
    assert.ok(await run(`document.querySelector('#free-core').innerText.includes(${JSON.stringify(label)})`));
    checks.push({width,concern:chosen.concern,detailShownImmediately:true,answersInHook:true,answersInFreeReport:true});
   }
  }
  if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
  init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:"localStorage.removeItem('sajudang-session');localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');"})).identifier;
  await send('Page.navigate',{url:origin+'/?step=a5'});
  await until("document.querySelectorAll('.entry-concern').length===7",'fresh visit concerns');
  await run("document.querySelector('.entry-concern').click()");
  await until("!!document.querySelector('.entry-situation .og button')",'fresh visit detail');
  await run("document.querySelector('.entry-situation .og button').click()");
  await until("!document.querySelector('.entry-situation button.btn').disabled",'selected answer ready');
  await run("document.querySelector('.entry-situation button.btn').click()");
  await until("location.search.includes('a3')",'birth follows detailed concern on first visit');
  checks.push({freshVisit:true,order:'concern > situation > birth'});
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'production-browser-check.json'),JSON.stringify({scope:'live production; synthetic input; checkout navigation only, no charge',checks,situationFirst:true,errors},null,2));
  fs.rmSync(path.join(out,'production-browser-failure.json'),{force:true});
  console.log(JSON.stringify({checks,situationFirst:true,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'production-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill()});
