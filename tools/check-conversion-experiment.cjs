// Exercise compiled Next pages through browser interception. No web server is
// launched. Files stay in the build/public roots; API uses loopback review data.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-reading-value');
const out=path.resolve(process.env.REVIEW_OUTPUT_DIR||'output/personal-reading-20261006'),api='http://127.0.0.1:8056';
const origin=process.env.REVIEW_WEB_ORIGIN||'https://sajudang-btd161tms-fewfs-projects-83cc0821.vercel.app',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24276,errors=[],checks=[],observed=[];let experimentSid="browser-0000000000000001";
const apiServer=spawn(path.join(process.env.LOCALAPPDATA,'Programs/Python/Python311/python.exe'),['-X','utf8',path.resolve('tools/serve-free-consultation-review.py')],{env:{...process.env,FREE_REVIEW_PORT:'8056',FREE_REVIEW_ROOT:process.cwd()},windowsHide:true,stdio:'ignore'});
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--disable-extensions','--no-first-run',`--remote-debugging-port=${port}`,
 `--user-data-dir=${path.join(os.tmpdir(),'sjd-free-app-'+Date.now())}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws,failRelay=false;
 try{
  let ready=false;for(let i=0;i<100;i++){try{if((await fetch(api+'/health')).ok){ready=true;break}}catch{}await pause(100)}assert.ok(ready,'review API ready');
  let birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(api+'/v1/chart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(birth)});
  assert.ok(response.ok);let chart=await response.json();
  let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break}catch{}await pause(100)}
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let sequence=0;const pending=new Map();
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence,timer=setTimeout(()=>reject(Error(method+' timeout')),60000);pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}))});
  ws.onmessage=async e=>{
   const m=JSON.parse(e.data);
   if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}
   if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);
   if(m.method!=='Fetch.requestPaused')return;
   const req=m.params.request,u=new URL(req.url);
   try {
    if(u.origin===origin && u.pathname.startsWith('/api/backend/')) {
     if(u.pathname.endsWith('/v1/events'))observed.push(...JSON.parse(req.postData).events);
     const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search,{method:req.method,headers:{'Content-Type':'application/json'},body:['GET','HEAD'].includes(req.method)?undefined:req.postData});
     await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:r.status,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(await r.arrayBuffer()).toString('base64')});
    } else if(u.origin===origin && u.pathname==='/api/sales-status') {
     await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify({ready:false,reason:'gateway_setup'})).toString('base64')});
    } else {await send('Fetch.continueRequest',{requestId:m.params.requestId});}
   } catch(error) {if(error?.code!==-32602)errors.push(String(error));}
  };
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<150;i++){if(await run(expression))return;await pause(200)}console.log(await run('JSON.stringify({hash:location.hash,y:scrollY,top:document.querySelector("#free-period")?.getBoundingClientRect().top,margin:document.querySelector("#free-period")&&getComputedStyle(document.querySelector("#free-period")).scrollMarginTop})'));fs.writeFileSync(path.join(out,'anchor-failure.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));throw Error('Timed out: '+label)};
  await send('Page.enable');await send('Runtime.enable');await send('Fetch.enable',{patterns:[{urlPattern:'*'}]});

  let init;
  async function load(width,concern='money',lens='pungun',rest=false){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,...(concern==='money'?{choice:'pay',choice3:'keep'}:{}),choice4:rest?'overloaded':'ready',choice5:rest?'pause':'compare'}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.removeItem('sd.qa');localStorage.setItem('sajudang-sid',${JSON.stringify(experimentSid)});Object.defineProperty(navigator,'webdriver',{get:()=>false});`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('.first-reading-preview-card').length===3",'three preview cards');
  }

  for(const width of [320,390,1366]){
   for(const arm of [0,1]){
    experimentSid=arm===0?'browser-0000000000000001':'browser-0000000000000000';
    await load(width,'money');
    await run("document.querySelector('.first-reading-preview>a.btn').click()");
    await until("!!document.querySelector('[data-free-experiment]')",'experiment mounted');
    await run("document.querySelector('[data-free-experiment]').scrollIntoView()");
    await until(`document.querySelector('[data-free-experiment]').dataset.freeExperiment==='${arm}'`,'correct arm');
    assert.equal(await run("document.querySelectorAll('.specific-reading-closeup').length"),arm);
    if(arm===1)assert.equal(await run("document.querySelector('.specific-reading-closeup h2').innerText"),await run("document.querySelector('.portrait-verdict').innerText"));
    await pause(1400);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    fs.writeFileSync(path.join(out,`${width}-experiment-${arm}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await run("document.querySelector('[data-free-feedback]').scrollIntoView()");
    await pause(150);
    await run("document.querySelector('[data-free-feedback] .reading-feedback-options button').click();document.querySelectorAll('[data-free-feedback] .reading-feedback-options')[1].querySelector('button').click()");
    assert.equal(await run("document.querySelectorAll('[data-free-feedback] button:disabled').length"),7);
    await run("document.querySelector('.reading-paid-next button').click()");
    await until("!!document.querySelector('.checkout-reading-intent')",'same question checkout');
    await pause(4500);
    checks.push({width,arm,sourceMatches:true,feedbackOptional:true,checkoutContinues:true});
   }
  }
  for(const sid of ['browser-0000000000000000','browser-0000000000000001']){
   for(const name of ['free_reading_exposed','free_feedback_view','free_specificity','free_purchase_intent','free_offer_click'])assert.ok(observed.some(e=>e.sid===sid&&e.name===name&&e.n===2),sid+' '+name);
  }
  assert.ok(observed.every(e=>!('chart_id' in e)&&!('birth' in e)&&!('concern' in e)));
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'experiment-browser-check.json'),JSON.stringify({scope:'Both real candidate arms, isolated API only; all payment endpoints disabled',checks,eventNames:[...new Set(observed.map(e=>e.name))],errors},null,2));
  await send('Browser.close');
 }finally{ws?.close();browser.kill();apiServer.kill()}
})().catch(error=>{console.error(error);process.exitCode=1;browser.kill();apiServer.kill()});
