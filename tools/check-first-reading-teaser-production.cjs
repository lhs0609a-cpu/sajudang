// Exercise compiled Next pages through browser interception. No web server is
// launched. Files stay in the build/public roots; API uses loopback review data.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-free-consultation');
const out=path.resolve('output/first-reading-teaser-20261004'),api='https://sajudang-api.fly.dev';
const origin='https://saju.megaload.co.kr',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24250,errors=[],checks=[];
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
  for(const width of [390,1366]){
   for(const concern of ['money','work','love','people','dir','health','real_estate']){
    await load(width,'pungun',false,false,concern);
    await send('Page.navigate',{url:origin+'/?step=a7'});
    await until("document.querySelectorAll('.first-reading-preview-card').length===3",'three preview cards');
    assert.ok(await run("document.querySelectorAll('.teaser-mask').length>=3"));
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    assert.equal(await run("document.querySelectorAll('.first-reading-payoff').length"),0);
    if(concern==='money'){
     const shot=await send('Page.captureScreenshot',{format:'png'});
     fs.writeFileSync(path.join(out,`${width}-production-first.png`),Buffer.from(shot.data,'base64'));
    }
    await run("document.querySelector('.first-reading-preview>a.btn').click()");
    await until("!!document.querySelector('[data-teaser-payoff=free]')",'actual answers in free detail');
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    if(concern==='money'){
     const shot=await send('Page.captureScreenshot',{format:'png'});
     fs.writeFileSync(path.join(out,`${width}-production-free.png`),Buffer.from(shot.data,'base64'));
     await until("!!document.querySelector('.reading-paid-next .teaser-mask')",'paid answer mask');
     await run("document.querySelector('.reading-paid-next button').click()");
     await until("location.search.includes('step=d1')",'checkout question');
     await until("!!document.querySelector('.checkout-reading-intent')",'checkout intent');
    }
    checks.push({width,concern,threeQuestions:true,freePayoff:true,noOverflow:true});
   }
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'production-browser-check.json'),JSON.stringify({scope:'live production; synthetic input; checkout navigation only, no charge',checks,maskedPreview:true,errors},null,2));
  fs.rmSync(path.join(out,'production-browser-failure.json'),{force:true});
  console.log(JSON.stringify({checks,maskedPreview:true,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'production-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill()});
