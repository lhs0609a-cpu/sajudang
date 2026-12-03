// Real local browser tasks; no production requests or payment operations.
const {spawn}=require('node:child_process');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const base=process.env.SJD_QA_BASE||'http://127.0.0.1:3066',api=process.env.SJD_QA_API||'http://127.0.0.1:8066';
const out=path.resolve(process.env.SJD_QA_OUTPUT||'output/quality-95-review/journeys');fs.mkdirSync(out,{recursive:true});
const pause=ms=>new Promise(r=>setTimeout(r,ms)),results=[],errors=[];
const port=22000+Math.floor(Math.random()*700);
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-quality95-task-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws;
 const save=()=>fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({results,errors,complete:false},null,2));
 try{
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(base+'/api/backend/v1/chart',{method:'POST',headers:{origin:base,'content-type':'application/json'},body:JSON.stringify(birth)});
  assert.equal(response.status,200,await response.clone().text());const chart=await response.json();
  results.push({id:'same_origin',passed:true});
  const foreign=await fetch(base+'/api/backend/v1/chart',{method:'POST',headers:{origin:'https://untrusted.example','content-type':'application/json'},body:JSON.stringify(birth)});
  assert.equal(foreign.status,403);results.push({id:'foreign_origin_rejected',passed:true});
  let pages;for(let i=0;i<100;i++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.some(p=>p.type==='page'))break}catch{}await pause(100)}
  ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let id=0;const pending=new Map();
  const send=(method,params={})=>new Promise((resolve,reject)=>{const n=++id,t=setTimeout(()=>reject(Error(method+' timeout')),20000);pending.set(n,{resolve:x=>{clearTimeout(t);resolve(x)},reject:x=>{clearTimeout(t);reject(x)}});ws.send(JSON.stringify({id:n,method,params}))});
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);if(m.method==='Fetch.requestPaused')void send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:503,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify({detail:'품질 검사 중 연결 실패'})).toString('base64')})};
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value};
  const until=async expression=>{for(let n=0;n<160;n++){if(await run(`Boolean(${expression})`))return;await pause(200)}throw Error('Timeout '+expression)};
  const click=async text=>{const target=`[...document.querySelectorAll('button')].find(b=>b.innerText.includes(${JSON.stringify(text)})&&!b.disabled)`;await until(target);await run(`${target}.click()`);await pause(300)};
  const visit=async route=>{await send('Page.navigate',{url:base+route});await until("document.readyState==='complete' && document.querySelector('[data-screen]')");await pause(500)};
  await send('Page.enable');await send('Runtime.enable');
  const state={admin:false,adminSet:true,chartId:chart.chart_id,features:chart.features,cur:'pungun',concern:'work',concernSet:true,topicPick:null,year:1993,month:11,day:25,sex:'F',sexSet:true,hourKnown:false,hour:null,minute:0,city:'서울',tier:'free'};
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');if(!sessionStorage.getItem('quality95-seeded')){localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});sessionStorage.setItem('quality95-seeded','1');}`});
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
  await visit('/?step=a5b');
  await until("document.querySelectorAll('.entry-situation .og').length===5");
  await until("Object.keys(document.querySelector('.entry-situation .og button')).some(k=>k.startsWith('__reactProps'))");
  const choice=await run("(()=>{const b=document.querySelectorAll('.entry-situation .og')[4].querySelector('button');b.click();return b.innerText})()");await pause(250);
  await click('고른 답만 반영');await until("document.querySelector('[data-screen=a7]')");
  const kept=await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick");
  assert.equal(kept.choice,'');assert.ok(kept.choice5);assert.ok(!kept.choice4);results.push({id:'partial_entry',passed:true,selectedSlots:[5]});save();
  await visit('/?step=a4');await click('시간을 모르겠습니다');await until("document.querySelector('[data-screen=a6]')");results.push({id:'optional_personality',passed:true});
  await visit('/pay?step=d0');await until("document.querySelector('.reading-basis-answers')");
  assert.ok(await run(`document.querySelector('.reading-basis-answers').innerText.includes(${JSON.stringify(choice)})`));results.push({id:'partial_free_reading',passed:true});
  await click('오늘 할 일');
  assert.equal(await run("document.activeElement.classList.contains('practice-mission')"),true);results.push({id:'reading_navigation',passed:true});
  const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,'partial-reading.png'),Buffer.from(shot.data,'base64'));save();
  await send('Page.reload');await until("document.querySelector('.reading-basis-answers')");
  assert.ok(await run(`document.querySelector('.reading-basis-answers').innerText.includes(${JSON.stringify(choice)})`));results.push({id:'partial_refresh',passed:true});
  await send('Fetch.enable',{patterns:[{urlPattern:'*/api/backend/v1/report',requestStage:'Request'}]});
  await visit('/pay?step=d0');await until("document.body.innerText.includes('품질 검사 중 연결 실패')");
  await send('Fetch.disable');await click('무료 해석 다시 불러오기');await until("document.querySelector('.reading-basis-answers')");
  assert.ok(await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick.choice5"));results.push({id:'report_retry_keeps_answers',passed:true});
  // Reopen the questions with no stored answer; one answer must suffice here too.
  await run("(()=>{const s=JSON.parse(localStorage.getItem('sajudang-session'));s.state.topicPick=null;localStorage.setItem('sajudang-session',JSON.stringify(s))})()");
  await visit('/pay?step=d0');await until("document.querySelectorAll('.extraask .og').length===5");
  await run("document.querySelectorAll('.extraask .og')[4].querySelector('button').click()");await pause(250);
  await click('답을 반영해 해석 보기');await until("document.querySelector('.reading-basis-answers')");
  const final=await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick");assert.equal(final.choice,'');assert.ok(final.choice5);
  results.push({id:'partial_followup',passed:true});
  await click('고른 상황 바꾸기');await until("document.querySelectorAll('.entry-situation .og').length===5");
  const changed=await run("(()=>{const b=document.querySelectorAll('.entry-situation .og')[4].querySelectorAll('button')[1];b.click();return b.innerText})()");await pause(250);
  await click('고른 답만 반영');await until("document.querySelector('[data-screen=d0]') && document.querySelector('.reading-basis-answers')");
  assert.ok(await run(`document.querySelector('.reading-basis-answers').innerText.includes(${JSON.stringify(changed)})`));
  results.push({id:'edit_answer_returns_to_reading',passed:true});assert.deepEqual(errors,[]);
  const priceStarted=Date.now();
  await visit('/pay?step=d1');
  await until("document.querySelectorAll('.conversion-product').length===1");
  const firstProductMs=Date.now()-priceStarted;
  results.push({id:'current_product_before_expanding_all',passed:true,firstProductMs});
  await run("[...document.querySelectorAll('details summary')].find(s=>s.innerText.includes('다른 열람 방식')).click()");
  await until("document.querySelectorAll('.conversion-product').length>1");
  results.push({id:'additional_products_load_on_demand',passed:true});
  const priceShot=await send('Page.captureScreenshot',{format:'png'});
  fs.writeFileSync(path.join(out,'purchase-ready.png'),Buffer.from(priceShot.data,'base64'));
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({results,errors,complete:true},null,2));
  console.log(JSON.stringify({passed:results.length,errors:errors.length}));
 }catch(e){results.push({id:'unfinished_task',passed:false,error:String(e)});save();throw e}
 finally{ws?.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
