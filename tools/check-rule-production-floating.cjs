// Exercise compiled Next pages through browser interception. No web server is
// launched. Files stay in the build/public roots; API uses loopback review data.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-free-consultation');
const out=path.resolve('output/rule-readings-20261004/floating'),api='https://sajudang-api.fly.dev';
const origin='https://saju.megaload.co.kr',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24251,errors=[],checks=[];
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
  for(const width of [320,390,1366]){
   await load(width);
   for(const route of ['/?step=a7&admin=0','/pay?step=d0','/lobby?tab=b2','/fortune']){
    await send('Page.navigate',{url:origin+route});
    await until("!!document.querySelector('.utility-footer .seats-shortcut a')",'floating links');
    await pause(500);
    for(const scroll of [0,100000]){
     await run(`scrollTo(0,${scroll})`);await pause(150);
     const positions=await run(`(()=>{const f=document.querySelector('.utility-footer');return {fixed:getComputedStyle(f).position==='fixed',overflow:document.documentElement.scrollWidth>innerWidth,links:[...f.querySelectorAll('a')].map(a=>{const r=a.getBoundingClientRect();return {visible:r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth,clickable:a.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),height:r.height,href:a.getAttribute('href')}})}})()`);
     assert.ok(positions.fixed);assert.equal(positions.overflow,false);assert.equal(positions.links.length,2);
     positions.links.forEach(l=>{assert.ok(l.visible&&l.clickable);assert.ok(l.height>=44)});
    }
    checks.push({width,route,fixed:true,visibleAfterScroll:true,clickable:true});
   }
   await run('scrollTo(0,0)');
   fs.writeFileSync(path.join(out,`${width}-floating.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
   await run("document.querySelector('.utility-footer .seats-shortcut a').click()");
   await until("location.pathname==='/lobby'&&location.search.includes('b2')",'twenty seats destination');
   await run("document.querySelector('.utility-footer .fortune-shortcut a').click()");
   await until("location.pathname==='/fortune'",'fortune destination');
   await send('Page.reload');
   await until("getComputedStyle(document.querySelector('.utility-footer')).position==='fixed'",'still floating after reload');
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'production-browser-check.json'),JSON.stringify({scope:'live production; synthetic input; checkout navigation only, no charge',checks,persistentShortcuts:true,errors},null,2));
  fs.rmSync(path.join(out,'production-browser-failure.json'),{force:true});
  console.log(JSON.stringify({checks,persistentShortcuts:true,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'production-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill()});
