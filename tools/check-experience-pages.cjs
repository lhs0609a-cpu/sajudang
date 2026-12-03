const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const measure=require('./experience-viewport.cjs');
const before=process.argv.includes('--before'),base=before?'https://saju.megaload.co.kr':'http://localhost:3038';
const api=before?'https://sajudang-api.fly.dev':'http://127.0.0.1:8041';
const warmBase=before?base:'http://127.0.0.1:3038';
const probe=process.argv.includes('--probe');
const supplement=process.argv.includes('--supplement');
const out=path.resolve('output/experience-10000/pages-'+(probe?'probe':(supplement?'extra-':'')+(before?'before':'after')));fs.mkdirSync(out,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function request(route,body){const r=await fetch(api+route,{method:body?'POST':'GET',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});assert.ok(r.ok,route+' '+r.status);return r.json()}
(async()=>{
 // Cold development compilation must finish before browser observations begin.
 let ready;
 for(let attempt=0;attempt<8;attempt++){
  try{ready=await fetch(warmBase+'/?step=a1',{signal:AbortSignal.timeout(180000)});break;}
  catch(error){if(attempt===7)throw error;await sleep(3000);}
 }
 assert.ok(ready.ok,'frontend readiness '+ready.status);await ready.text();
 const chart=await request('/v1/chart',{year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'});
 const spec=await request('/v1/report/topic/work?lens_id=pungun');
 const topic={chartId:chart.chart_id,lensId:'pungun',concern:'work'};for(let j=1;j<=5;j++)topic[j===1?'choice':'choice'+j]=spec[j===1?'options':'options'+j][0].id;
 const state={admin:false,adminSet:true,chartId:chart.chart_id,features:chart.features,cur:'pungun',concern:'work',concernSet:true,topicPick:topic,year:1993,month:11,day:25,sex:'F',sexSet:true,hourKnown:false,hour:null,minute:0,city:'서울',tier:'free'};
 const port=20100+Math.floor(Math.random()*300);
 const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run','--host-resolver-rules=MAP localhost 127.0.0.1',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-pages-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
 let ws;
 try{
  let pages;for(let n=0;n<600;n++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.some(p=>p.type==='page'))break}catch{}await sleep(100)}
  assert.ok(pages?.some(p=>p.type==='page'),'Browser debugging target did not start');
  ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let seq=0;const pending=new Map(),errors=[];
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq,t=setTimeout(()=>reject(Error(method+' timeout')),20000);pending.set(id,{resolve:v=>{clearTimeout(t);resolve(v)},reject:e=>{clearTimeout(t);reject(e)}});ws.send(JSON.stringify({id,method,params}))});
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)(m.error?p.reject(m.error):p.resolve(m.result))}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);if(m.method==='Fetch.requestPaused'){const u=new URL(m.params.request.url);void send('Fetch.continueRequest',{requestId:m.params.requestId,url:api+u.pathname.replace(/^\/api\/backend/,'')+u.search})}};
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
  await send('Page.enable');await send('Runtime.enable');
  if(!before)await send('Fetch.enable',{patterns:[{urlPattern:'*localhost:8000/v1/*'},{urlPattern:'*localhost:3038/api/backend/v1/*'}]});
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});`});
  const routes=[...['a1','a2','a3','a4','a4b','a5','a5b','a6','a7'].map(s=>['/?step='+s,s]),...['b1','b2','b3','b4'].map(s=>['/lobby?tab='+s,s]),...['c1','c2','c3','c4','c5','c6'].map(s=>['/report/pungun?tab='+s,s]),['/summary','c7'],['/fortune','c4'],['/fortune/result?product=annual_flow','c4'],['/daily','g1'],['/relay','h1'],['/me','f2'],['/me?tab=r1','r1'],['/legal','legal'],['/pay?step=d0','d0'],['/pay?step=d1','d1'],['/pay?step=d2','d2'],['/missing-quality-test','missing']];
  const extraRoutes=[['/library/quality-audit-missing','library'],['/s/quality-audit-missing','share'],['/me?mode=login','f2'],['/me?mode=signup','f2']];
  const activeRoutes=supplement?extraRoutes:routes;
  const previous=process.argv.includes('--resume')&&fs.existsSync(path.join(out,'results.json'))?JSON.parse(fs.readFileSync(path.join(out,'results.json'),'utf8')):null;
  assert.ok(!previous||previous.errors.length===0,'Cannot resume a run with browser errors');
  const results=previous?.results??[];
  for(const width of [390,320]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:true});
   for(const [route,expected] of activeRoutes){
    if(probe&&!['a4','d1'].includes(expected))continue;
    if(results.some(r=>r.route===route&&r.width===width))continue;
    if(!before){const warm=await fetch(warmBase+route,{signal:AbortSignal.timeout(180000)});await warm.text();}
    try { await send('Page.navigate',{url:base+route}); }
    catch(error) { if(!String(error).includes('Page.navigate timeout'))throw error; await send('Page.stopLoading'); await send('Page.navigate',{url:base+route}); }
    let styled=false;
    for(let n=0;n<240;n++){
      styled=await run(`Boolean(document.querySelector('${expected==='missing'?'h1':expected==='share'?'.phone .scr':'[data-screen]'}')) && innerWidth===${width} && [...document.querySelectorAll('link[rel=stylesheet]')].filter(e=>e.href.includes('/_next/')).every(e=>Boolean(e.sheet))`);
      if(styled)break;await sleep(250);
    }
    assert.ok(styled,'Styles and viewport did not settle: '+route);
    await sleep(before?1000:1800);
    await run("window.scrollTo(0,0);window.dispatchEvent(new Event('pointerdown'))");await sleep(100);
    const top=await run('('+measure.toString()+')()');
    await run('window.scrollTo(0,Math.max(0,document.documentElement.scrollHeight*.5-innerHeight/2))');await sleep(150);
    const middle=await run('('+measure.toString()+')()');
    results.push({route,expected,width,actual:top.screen,top,middle});
    if(width===390&&['c2','d0','d1','a3'].includes(expected)){
     const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,expected+'.png'),Buffer.from(shot.data,'base64'));
    }
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({results,errors,complete:false},null,2));
   }
  }
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({results,errors,complete:true},null,2));
  console.log(JSON.stringify({routes:results.length/2,viewports:2,observations:results.length*2,errors:errors.length}));
 }finally{if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
