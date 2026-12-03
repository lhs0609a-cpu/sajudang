// Exercise compiled Next pages through browser interception. No web server is
// launched. Files stay in the build/public roots; API uses loopback review data.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-reading-value');
const out=path.resolve(process.env.REVIEW_OUTPUT_DIR||'output/personal-reading-20261006'),api='http://127.0.0.1:8056';
const origin=process.env.REVIEW_WEB_ORIGIN||'https://sajudang-btd161tms-fewfs-projects-83cc0821.vercel.app',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24276,errors=[],checks=[];
const apiServer=spawn(path.join(process.env.LOCALAPPDATA,'Programs/Python/Python311/python.exe'),['-X','utf8',path.resolve('tools/serve-free-consultation-review.py')],{env:{...process.env,FREE_REVIEW_PORT:'8056',FREE_REVIEW_ROOT:process.cwd()},windowsHide:true,stdio:'ignore'});
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--disable-extensions','--no-first-run',`--remote-debugging-port=${port}`,
 `--user-data-dir=${path.join(os.tmpdir(),'sjd-free-app-'+Date.now())}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws,failRelay=false,paidFixture=false;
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
     if(paidFixture && u.pathname==='/api/backend/v1/report') {
      const fixture=JSON.parse(fs.readFileSync(path.join(out,'paid-fixture.json'),'utf8'));fixture.chart_id=chart.chart_id;
      await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify(fixture)).toString('base64')});return;
     }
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
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('.first-reading-preview-card').length===3",'three preview cards');
  }
  for(const width of [320,390,1366]){
   for(const concern of ['money','work','love','people','dir','health','real_estate']){
    await load(width,concern);
    assert.equal(await run("document.querySelectorAll('.teaser-mask-inline').length"),3);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'preview overflow');
    assert.ok(await run("document.querySelector('.first-reading-preview').innerText.length>750"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-first.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await run("document.querySelector('.teaser-answer-link[href$=\"#free-period\"]').click()");
    await until("!!document.querySelector('[data-free-casebook=complete]')",'free detailed case');
    await until("location.hash==='#free-period' && document.querySelector('#free-period').getBoundingClientRect().top>=0 && document.querySelector('#free-period').getBoundingClientRect().top<250",'cross-page anchor');
    assert.equal(await run("document.querySelectorAll('[data-free-chapter]').length"),5);
    assert.ok(await run("!!document.querySelector('[data-personal-portrait]')"));
    assert.equal(await run("document.querySelectorAll('.free-reading-supplement:not([open])').length"),3);
    await run("document.querySelector('.free-reading-index a[href=\"#free-core\"]').click()");
    await until("location.hash==='#free-core'",'personal core anchor');
    assert.ok(await run("document.querySelector('.portrait-verdict').innerText.length>15"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-personal-core.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));

    assert.ok(await run("document.body.innerText.includes('첫 풀이에서 멈췄던 시기의 답')"));
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'free overflow');
    await run("document.querySelector('.free-reading-index a[href=\"#free-casebook\"]').click()");
    await until("location.hash==='#free-casebook'",'casebook navigation');
    assert.ok(await run("document.querySelector('.free-reading-casebook').innerText.includes('이렇게 말해')"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-free-case.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    if(concern==='money'){
     assert.ok(await run("!!document.querySelector('[data-reading-notebook] .note-answer')"));
     assert.ok(await run("!document.querySelector('.reading-other-paths').open"));
     assert.ok(await run("!!(document.querySelector('.reading-paid-next').compareDocumentPosition(document.querySelector('.reading-other-paths')) & Node.DOCUMENT_POSITION_FOLLOWING)"));
     await run("document.querySelector('.reading-paid-next').scrollIntoView()");
     fs.writeFileSync(path.join(out,`${width}-paid-next.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
     await run("document.querySelector('.reading-paid-next button').click()");
     await until("!!document.querySelector('.checkout-reading-intent')",'paid question carried to checkout');
     assert.ok(await run("document.querySelector('h1.conversion-title').textContent===JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"));
    }
    if(concern==='money'){
     await until("!!document.querySelector('[data-selected-question-preview]')",'selected preview ready');
     assert.ok(await run("document.querySelector('[data-selected-question-preview]').innerText.includes(JSON.parse(sessionStorage.getItem('sd.reading-intent')).excerpt)"));
    }
    checks.push({width,concern,concreteTeaser:true,freeResolution:true,casebook:true,directAnchor:true,noOverflow:true});
   }
   await load(width,'money','pungun',true);
   await run("document.querySelector('.first-reading-preview>a.btn').click()");
   await until("document.querySelectorAll('[data-free-chapter]').length===5",'rest reading');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next,.free-reading-casebook').length"),0);
   await load(width,'money','dongja');
   await run("document.querySelector('.first-reading-preview>a.btn').click()");
   await until("document.querySelectorAll('[data-free-chapter]').length===5",'free only reading');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next').length"),0);
  }

  await load(390,'money');
  await run("document.querySelector('.first-reading-preview>a.btn').click()");
  await until("!!document.querySelector('[data-reading-notebook]')",'notebook ready');
  await run("document.querySelector('.note-editor').open=true;document.querySelector('[data-reading-notebook]').scrollIntoView()");
  await run(`document.querySelectorAll('.note-editor textarea').forEach((el,i)=>{Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(el,['확인한 계약 조건','약속을 문서로 확인하기','일주일 뒤 다시 비교하기'][i]);el.dispatchEvent(new Event('input',{bubbles:true}));});`);
  await pause(150);
  await run("document.querySelector('.note-editor button').click()");
  await until("JSON.parse(localStorage.getItem('sd.reading-notes.v1')||'[]').length===1",'saved note');
  assert.ok(await run("JSON.parse(localStorage.getItem('sd.reading-notes.v1'))[0].facts==='확인한 계약 조건'"));
  const coreAnswer=await run("document.querySelector('[data-reading-notebook] .note-answer').innerText");
  assert.ok(await run("document.querySelector('[data-reading-notebook] .note-answer').innerText.includes(document.querySelector('.portrait-verdict').innerText)"));
  fs.writeFileSync(path.join(out,'390-value-note.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await send('Page.navigate',{url:origin+'/me'});
  await until("!!document.querySelector('[data-saved-reading-notes] details')",'persisted note');
  await run("document.querySelector('[data-saved-reading-notes] details').open=true;document.querySelector('[data-saved-reading-notes]').scrollIntoView()");
  assert.equal(await run("document.querySelector('[data-saved-reading-notes] .note-answer').innerText"),coreAnswer);
  assert.ok(await run("document.querySelector('[data-saved-reading-notes]').innerText.includes('약속을 문서로 확인하기')"));
  fs.writeFileSync(path.join(out,'390-saved-note.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await load(390,'money');
  await run("document.querySelector('.first-reading-preview>a.btn').click()");
  await until("!!document.querySelector('.reading-paid-next')",'paid question');
  await run("document.querySelector('.reading-paid-next button').click()");
  await until("!!document.querySelector('[data-selected-question-preview]')",'actual excerpt');
  const selected=await run("JSON.parse(sessionStorage.getItem('sd.reading-intent'))");
  fs.writeFileSync(path.join(out,'390-selected-checkout.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await send('Page.navigate',{url:origin+'/report/pungun?tab=c2&chapter='+selected.chapterId});
  await until("!!document.querySelector('.reading-navigator')",'locked report ready');
  await pause(300);
  assert.equal(await run("document.querySelectorAll('[data-reading-notebook]').length"),0,'locked chapter cannot become a note');
  paidFixture=true;
  await send('Page.navigate',{url:origin+'/report/pungun?tab=c2&chapter='+selected.chapterId});
  await until("!!document.querySelector('[data-reading-notebook]')",'paid fixture answer');
  assert.equal(await run("document.querySelector('[data-reading-notebook] h3').innerText"),selected.question);
  assert.ok(await run("document.querySelector('[data-reading-notebook] .note-answer').innerText.length>60"));
  assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
  fs.writeFileSync(path.join(out,'390-paid-answer.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  paidFixture=false;
  fs.writeFileSync(path.join(out,'value-browser-check.json'),JSON.stringify({savedActualAnswer:true,savedPersonalFacts:true,persistedOnLibrary:true,actualCheckoutExcerpt:true,lockedChapterHidden:true,paidQuestionMatches:true,paidResponse:'explicit local engine fixture; no entitlement or charge in production'},null,2));

  const personalChecks=[];
  const samples=JSON.parse(fs.readFileSync(path.join(out,'samples.json'),'utf8'));
  for(const sample of samples.slice(0,5)) {
   const [year,month,day]=sample.birth.slice(0,10).split('-').map(Number);
   const time=sample.birth.match(/(\d{2}):00/);
   birth={year,month,day,hour:time?Number(time[1]):null,minute:time?0:null,sex:sample.birth.endsWith('여성')?'F':'M',hour_known:!!time,birth_city:'서울'};
   const response=await fetch(api+'/v1/chart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(birth)});
   assert.ok(response.ok);chart=await response.json();
   await load(390,'money');
   await run("document.querySelector('.teaser-answer-link[href$=\"#free-core\"]').click()");
   await until("!!document.querySelector('.portrait-verdict')",'new birth personalised');
   const title=await run("document.querySelector('.portrait-verdict').innerText");
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   personalChecks.push({birth:sample.birth,pattern:sample.pattern,title});
  }
  assert.ok(new Set(personalChecks.map(x=>x.title)).size>=4,'different chart patterns must have different first conclusions');
  fs.writeFileSync(path.join(out,'personal-browser-check.json'),JSON.stringify({origin,personalChecks,errors},null,2));
  const copyChecks=[];
  for(const width of [320,390,1366]) {
   await load(width);
   for(const [route,needle] of [
    ['/?step=a1','열심히 사는데,'],['/?step=a2','어떻게 부르면'],
    ['/?step=a3','어느 날 시작됐나요.'],['/?step=a4','아는 만큼만'],
    ['/?step=a4b','내가 생각하는 나와'],['/?step=a5','솔직히, 지금 뭐가'],
    ['/?step=a5b','정말 답답한 건,'],['/lobby?tab=b2','같은 고민도,'],
    ['/fortune','계속 마음에 걸린 그 질문'],['/daily','오늘도 평소처럼?'],
    ['/me','그때 마음에 걸린 말,'],['/summary','또 같은 고민 앞에 섰을 때'],
   ]) {
    await send('Page.navigate',{url:origin+route});
    await until(`document.body.innerText.includes(${JSON.stringify(needle)})`,'copy '+route);
    await pause(150);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'copy overflow '+width+' '+route);
    copyChecks.push({width,route,heading:true,noOverflow:true});
    if(['/?step=a1','/lobby?tab=b2','/fortune'].includes(route))fs.writeFileSync(path.join(out,`${width}-journey-${route.includes('lobby')?'lobby':route.includes('fortune')?'store':'home'}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
   }
  }
  fs.writeFileSync(path.join(out,'journey-browser-check.json'),JSON.stringify({origin,copyChecks,errors},null,2));
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'app-browser-check.json'),JSON.stringify({scope:'real candidate UI + frozen source isolated synthetic API; payments disabled',checks,errors},null,2));
  await send('Fetch.disable');
  await send('Page.navigate',{url:require('node:url').pathToFileURL(path.join(out,'compare.html')).href});
  await until("document.querySelectorAll('#left option').length>=10",'review artifact');
  fs.writeFileSync(path.join(out,'compare.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  console.log(JSON.stringify({checks,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill();apiServer.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'app-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill();apiServer.kill()});
