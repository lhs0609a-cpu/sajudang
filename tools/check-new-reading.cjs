// Production frontend, isolated synthetic API. Every backend call is intercepted.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict'),measure=require('./experience-viewport.cjs');
const root=path.resolve(process.env.SJD_AUDIT_OUT||'output/full-audit-20261001'),out=path.join(root,process.env.SJD_CONTENT_OUT||'content-browser');fs.mkdirSync(out,{recursive:true});
const fixture=JSON.parse(fs.readFileSync(path.join(root,'fixture-manifest.json'),'utf8'));
const base=process.env.SJD_QA_BASE||'https://saju.megaload.co.kr',sleep=ms=>new Promise(r=>setTimeout(r,ms));
const state={...fixture.birth,chartId:fixture.chart.chart_id,features:fixture.chart.features,sessionId:fixture.user.session_id,cur:'pungun',concern:'real_estate',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'all',admin:false,adminSet:true};
if(process.env.SJD_READING_CASE==='salary-rest')Object.assign(state,{concern:'money',topicPick:{chartId:fixture.chart.chart_id,lensId:'pungun',concern:'money',choice:'pay',choice2:'spread',choice3:'earn',choice4:'overloaded',choice5:'pause'}});
(async()=>{
const port=23000+Math.floor(Math.random()*300),browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-content-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
let ws;const previous=process.env.SJD_RESUME_CONTENT?JSON.parse(fs.readFileSync(path.join(out,'results.json'),'utf8')).rows:[];
const rows=previous.filter(r=>!r.error&&!r.screenshot_error),errors=[],requests=[];
try{
 let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break;}catch{}await sleep(100);}
 ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let seq=0,inflight=0;const pending=new Map();
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq,t=setTimeout(()=>{pending.delete(id);reject(Error(method+' timeout'));},30000);pending.set(id,{resolve:v=>{clearTimeout(t);resolve(v)},reject:e=>{clearTimeout(t);reject(e)}});ws.send(JSON.stringify({id,method,params}));});
 ws.onmessage=async e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result);}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);
  if(m.method==='Fetch.requestPaused'){
   inflight++;const q=m.params.request,u=new URL(q.url);let status=500,body={detail:'Fixture request failed'};
   try{let reqbody;try{reqbody=q.postData?JSON.parse(q.postData):undefined;}catch{}
    const r=await fetch('http://127.0.0.1:8678',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({method:q.method,path:u.pathname.replace(/^\/api\/backend/,'')+u.search,body:reqbody}),signal:AbortSignal.timeout(90000)});const d=await r.json();status=d.status;body=d.body;
    requests.push({method:q.method,path:u.pathname,status});
   }catch(error){errors.push({url:q.url,error:String(error)});}
   try{await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:status,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify(body)).toString('base64')});}catch(error){errors.push(String(error));}finally{inflight--;}
  }
 };
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 await send('Page.enable');await send('Runtime.enable');await send('Fetch.enable',{patterns:[{urlPattern:'*/api/backend/*'},{urlPattern:'*sajudang-api.fly.dev/*'}]});
 const until=async expression=>{for(let i=0;i<100;i++){if(await run(expression))return;await sleep(100);}throw Error('Not ready: '+expression);};
 const stored={...state,concern:'money',concernSet:true,topicPick:{chartId:state.chartId,lensId:'pungun',concern:'money',choice:'pay',choice2:'spread',choice3:'earn',choice4:'overloaded',choice5:'pause'}};
 const initialScript=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');if(!sessionStorage.getItem('restart-test-seeded')){localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state:stored,version:0}))});sessionStorage.setItem('restart-test-seeded','1');}`})).identifier;
 for(const width of [390,1366]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});
  if(rows.length)await run(`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state:stored,version:0}))})`);
  await send('Page.navigate',{url:base+'/?step=a5b'});await until("document.querySelectorAll('.entry-situation [aria-pressed=true]').length===5");
  // Existing answers are valid when reopening the same consultation.
  const restored=await run("document.querySelectorAll('.entry-situation [aria-pressed=true]').length");
  await until("[...document.querySelectorAll('a')].some(e=>e.innerText==='새로 시작')");
  await run("[...document.querySelectorAll('a')].find(e=>e.innerText==='새로 시작').click()");
  await until("[...document.querySelectorAll('button')].some(e=>e.innerText.includes('내 고민으로 무료 해석 보기'))");
  assert.equal(await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick"),null);
  assert.equal(await run("JSON.parse(localStorage.getItem('sajudang-session')).state.chartId"),state.chartId);
  await run("[...document.querySelectorAll('button')].find(e=>e.innerText.includes('내 고민으로 무료 해석 보기')).click()");
  await until("document.querySelectorAll('.entry-concern').length>0");
  await run("[...document.querySelectorAll('.entry-concern')].find(e=>e.innerText.includes('돈')).click()");
  await run("[...document.querySelectorAll('button')].find(e=>e.innerText.includes('상황을 더 알려주기')).click()");
  await until("document.querySelectorAll('.entry-situation [role=group]').length===5");
  assert.equal(await run("document.querySelectorAll('.entry-situation [aria-pressed=true]').length"),0);
  await send('Page.reload');await until("document.querySelectorAll('.entry-situation [role=group]').length===5");
  assert.equal(await run("document.querySelectorAll('.entry-situation [aria-pressed=true]').length"),0);
  const empty=await run("document.querySelector('.entry-situation').innerText");assert.ok(empty.includes('0개 답변'));
  await run("document.querySelector('.entry-situation').scrollIntoView({block:'start'})");
  const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,`${width}-empty.png`),Buffer.from(shot.data,'base64'));
  await run("document.querySelectorAll('.entry-situation [role=group]').forEach(g=>g.querySelector('button').click())");
  assert.equal(await run("document.querySelectorAll('.entry-situation [aria-pressed=true]').length"),5);
  await run("document.querySelector('.entry-situation button.btn').click()");await until("location.search.includes('step=a7')");
  const picked=await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick");
  await send('Page.navigate',{url:base+'/?step=a5b'});
  await until("document.querySelectorAll('.entry-situation [aria-pressed=true]').length===5");
  // Entering through the home CTA itself also starts fresh, without the nav link.
  await send('Page.navigate',{url:base+'/?step=a1'});await until("[...document.querySelectorAll('button')].some(e=>e.innerText.includes('내 고민으로 무료 해석 보기'))");
  await run("[...document.querySelectorAll('button')].find(e=>e.innerText.includes('내 고민으로 무료 해석 보기')).click()");
  await until("location.search.includes('step=a5')");
  assert.equal(await run("JSON.parse(localStorage.getItem('sajudang-session')).state.topicPick"),null);
  assert.equal(await run("JSON.parse(localStorage.getItem('sajudang-session')).state.concernSet"),false);
  rows.push({width,restored,newStartSelected:0,reloadSelected:0,editSelected:5,homeStartCleared:true,birthChartPreserved:true,picked,screenshot:`${width}-empty.png`});
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({rows,errors,complete:false},null,2));
 }
 assert.deepEqual(errors,[]);
 fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({rows,errors,complete:true,environment:'Candidate frontend with isolated synthetic API'},null,2));
}finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
