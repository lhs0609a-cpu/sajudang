// Browser regression: no payment provider calls; visits are marked as QA.
const {spawn}=require('node:child_process');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const production=process.argv.includes('--production');
const base=production?'https://saju.megaload.co.kr':'http://localhost:3038';
const api=production?'https://sajudang-api.fly.dev':'http://127.0.0.1:8000';
const port=19539,out=path.resolve('output/conversion-implementation'+(production?'/production':''));
const pause=ms=>new Promise(r=>setTimeout(r,ms));
fs.mkdirSync(out,{recursive:true});
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-conversion-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws;
 try {
  let pages;for(let i=0;i<80;i++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.some(p=>p.type==='page'))break;}catch{}await pause(250);}
  assert.ok(pages,'Browser unavailable');
  ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
  let id=0;const pending=new Map(),errors=[],events=[],checks=[];
  ws.onmessage=e=>{const x=JSON.parse(e.data);if(x.method==='Runtime.exceptionThrown')errors.push(x.params.exceptionDetails.text);if(x.method==='Network.requestWillBeSent'&&x.params.request.url.endsWith('/v1/events'))events.push(...JSON.parse(x.params.request.postData).events);if(x.id){const p=pending.get(x.id);pending.delete(x.id);x.error?p.reject(x.error):p.resolve(x.result);}};
  const send=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending.set(n,{resolve,reject});ws.send(JSON.stringify({id:n,method,params}));});
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value;};
  const until=async expr=>{for(let i=0;i<240;i++){if(await run(`Boolean(document.body && (${expr}))`))return;await pause(250);}throw Error('Timeout '+expr);};
  const click=async text=>{const expr=`[...document.querySelectorAll('button')].find(b=>b.textContent.includes(${JSON.stringify(text)})&&!b.disabled)`;await until(expr);await run(`${expr}.click()`);await pause(400);};
  const shot=async name=>{await pause(500);assert.equal(await run('document.documentElement.scrollWidth>innerWidth+1'),false,name+' overflow');const s=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(s.data,'base64'));};
  await send('Page.enable');await send('Runtime.enable');await send('Network.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  const chart=await(await fetch(api+'/v1/chart',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({year:1993,month:11,day:25,hour_known:false,sex:'F',birth_city:'서울'})})).json();
  assert.ok(chart.chart_id);
  const state={admin:false,adminSet:true,sessionId:'conversion_local_test',chartId:chart.chart_id,features:chart.features,year:1993,month:11,day:25,hourKnown:false,sex:'F',city:'서울',cur:'pungun',concern:'work',concernSet:true,tier:'free',paid:false,topicPick:null};
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');if(!sessionStorage.getItem('conversion-seeded')){localStorage.setItem('sajudang-session',JSON.stringify({state:${JSON.stringify(state)},version:0}));sessionStorage.setItem('conversion-seeded','1');}`});
  await send('Page.navigate',{url:base+'/?step=a1'});await until(`document.querySelector('[data-screen="a1"]')`);await pause(1000);
  for(const arm of [0,1]) {
   let sid;for(let i=0;i<100;i++){const s='conversion_browser_'+i;let h=2166136261;for(const c of 'situation-timing-v1:'+s)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;if(h%2===arm){sid=s;break;}}
   await run(`localStorage.setItem('sajudang-sid',${JSON.stringify(sid)})`);
   await send('Page.navigate',{url:base+'/?step=a5'});await until(`document.querySelector('.entry-concern')`);await pause(800);await click('무료 풀이 시작하기');
   await until(`document.querySelector('[data-screen="${arm===0?'a5b':'a3'}"]')`);
   checks.push({arm,next:arm===0?'a5b':'a3'});
  }
  await send('Page.navigate',{url:base+'/?step=a5b&next='+encodeURIComponent('/pay?step=d0')});
  await until(`document.querySelectorAll('.entry-situation [role="group"]').length===5`);await shot('01-situation-progress');
  await click('추가 답변 없이 풀이 보기');await until(`document.querySelector('.reading-basis')`);await pause(1000);
  assert.equal(await run('location.pathname'),'/pay');checks.push({skipReachesFreeReading:true});await shot('02-free-after-skip');
  await send('Page.navigate',{url:base+'/report/pungun?tab=c2'});await until(`document.querySelector('.reading-basis')`);assert.equal(await run('location.pathname'),'/report/pungun');checks.push({reportWithoutMandatoryQuestions:true});
  await send('Page.navigate',{url:base+'/pay?step=d1'});await until(`document.querySelector('.conversion-product')`);await run(`document.querySelector('.conversion-product').click()`);
  await until(`document.querySelector('[aria-label="추가 질문과 실제 미리보기 및 총액"] blockquote')`);
  await run(`document.querySelector('[aria-label="추가 질문과 실제 미리보기 및 총액"]').scrollIntoView()`);await shot('03-paid-value-card');
  assert.match(await run(`document.querySelector('[aria-label="추가 질문과 실제 미리보기 및 총액"]').innerText`),/총 [\d,]+원/);
  checks.push({personalPreviewAndTotal:true});
  await pause(4500);assert.ok(events.length);assert.ok(events.every(e=>e.name==='visit_context'&&e.yes===1));assert.deepEqual(errors,[]);
  checks.push({qaOnlyMetadata:true,runtimeErrors:0});
  fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify(checks,null,2));console.log(JSON.stringify(checks));
 } finally {ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
