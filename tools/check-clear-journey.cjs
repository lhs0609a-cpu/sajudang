// Production frontend, isolated synthetic API. Every backend call is intercepted.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict'),measure=require('./experience-viewport.cjs');
const root=path.resolve(process.env.SJD_AUDIT_OUT||'output/full-audit-20261001'),out=path.join(root,process.env.SJD_CONTENT_OUT||'content-browser');fs.mkdirSync(out,{recursive:true});
const fixture=JSON.parse(fs.readFileSync(path.join(root,'fixture-manifest.json'),'utf8'));
const base=process.env.SJD_QA_BASE||'https://saju.megaload.co.kr',sleep=ms=>new Promise(r=>setTimeout(r,ms));
const state={...fixture.birth,chartId:fixture.chart.chart_id,features:fixture.chart.features,sessionId:fixture.user.session_id,cur:'pungun',concern:'real_estate',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'all',admin:false,adminSet:true};
(async()=>{
const port=23000+Math.floor(Math.random()*300),browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-content-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
let ws;const rows=process.env.SJD_RESUME_JOURNEY?JSON.parse(fs.readFileSync(path.join(out,'results.json'),'utf8')).rows:[],errors=[],requests=[];
try{
 let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break;}catch{}await sleep(100);}
 ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
 let seq=0,inflight=0;const pending=new Map();
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq,t=setTimeout(()=>{pending.delete(id);reject(Error(method+' timeout'));},30000);pending.set(id,{resolve:v=>{clearTimeout(t);resolve(v)},reject:e=>{clearTimeout(t);reject(e)}});ws.send(JSON.stringify({id,method,params}));});
 ws.onmessage=async e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result);}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);
  if(m.method==='Fetch.requestPaused'){
   inflight++;const q=m.params.request,u=new URL(q.url);let status=500,body={detail:'Fixture request failed'};
   try{let reqbody;try{reqbody=q.postData?JSON.parse(q.postData):undefined;}catch{}
    const r=await fetch('http://127.0.0.1:'+(process.env.SJD_FIXTURE_PORT||'8678'),{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({method:q.method,path:u.pathname.replace(/^\/api\/backend/,'')+u.search,body:reqbody}),signal:AbortSignal.timeout(90000)});const d=await r.json();status=d.status;body=d.body;
    requests.push({method:q.method,path:u.pathname,status});
   }catch(error){errors.push({url:q.url,error:String(error)});}
   try{await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:status,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify(body)).toString('base64')});}catch(error){errors.push(String(error));}finally{inflight--;}
  }
 };
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 await send('Page.enable');await send('Runtime.enable');await send('Fetch.enable',{patterns:[{urlPattern:'*/api/backend/*'},{urlPattern:'*sajudang-api.fly.dev/*'}]});

 const profiles=JSON.parse(fs.readFileSync('apps/web/lib/character-profiles.json','utf8'));
 const cases=Object.keys(profiles).map((lens,i)=>({lens,choice:[null,'exam','rest'][i%3],concern:'work'}));
 cases.push({lens:'pungun',choice:'exam',concern:'work'},{lens:'pungun',choice:'rest',concern:'work'},{lens:'pungun',choice:'buy',concern:'real_estate'});
 cases.push({lens:'pungun',choice:'pay',concern:'money',topic:{choice:'pay',choice2:'spread',choice3:'earn',choice4:'overloaded',choice5:'pause'}});
 if(process.env.SJD_JOURNEY_SMOKE)cases.splice(3,cases.length-4);
 let init;
 for(const [index,c] of cases.entries()){
  if(process.env.SJD_RESUME_JOURNEY && index<rows.length)continue;
  if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
  const next={...state,cur:c.lens,concern:c.concern,hookReview:null,topicPick:c.choice?{chartId:fixture.chart.chart_id,lensId:c.lens,concern:c.concern,choice:c.choice,...c.topic}:null};
  init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state:next,version:0}))});`})).identifier;
  await send('Emulation.setDeviceMetricsOverride',{width:index%2?390:1366,height:900,deviceScaleFactor:1,mobile:!!(index%2)});
  await send('Page.navigate',{url:base+'/?step=a7'});await sleep(2200);
  for(let i=0;i<100&&inflight;i++)await sleep(200);
  assert.equal(await run("document.querySelectorAll('.hook-chapter').length"),1);
  assert.equal(await run("document.querySelectorAll('.hook-chapter .vt button').length"),0);
  const intro=await run("document.querySelector('.hook-chapter').innerText");
  assert.ok(!intro.includes('근로계약서'));
  const nextQuestion=await run("document.querySelector('.hook-next-actions button').innerText.replace(/ · 이어서 읽기$/, '').trim()");
  assert.ok(nextQuestion.length>8);
  await run("document.querySelector('.hook-next-actions button').click()");await sleep(900);
  for(let w=0;w<50&&await run("document.querySelectorAll('.hook-chapter').length")<2;w++)await sleep(200);
  assert.equal(await run("document.querySelectorAll('.hook-chapter').length"),2);
  const example=await run("document.querySelectorAll('.hook-chapter')[1].innerText");
  assert.ok(example.includes(nextQuestion),'Next reading must answer the question promised by its button');
  if(c.choice==='exam')assert.ok((intro+example).includes('시험'));
  if(c.choice==='rest')assert.ok((intro+example).includes('쉬'));
  const reject=index%2===0;
  await run(reject?"(()=>{const d=document.querySelector('.reading-feedback');d.open=true;d.querySelector('button').click();})()":"document.querySelector('.hook-next-actions button').click()");
  await sleep(1100);for(let i=0;i<100&&inflight;i++)await sleep(100);
  for(let w=0;w<50&&await run("document.querySelectorAll('.hook-chapter').length")<3;w++)await sleep(200);
  assert.equal(await run("document.querySelectorAll('.hook-chapter').length"),3);
  const action=await run("document.querySelectorAll('.hook-chapter')[2].innerText");
  if(c.topic){assert.ok(intro.includes('수입을 늘리는'));assert.ok(example.includes('보상'));assert.ok(action.includes('쉬어도'));assert.ok(!example.includes('나란히 적'));}
  if(reject)assert.ok(action.includes('맞지')||action.includes('다른'));
  assert.ok(!action.includes('틀린 문제'));
  await run("document.querySelector('.hook-next-actions button').click()");await sleep(900);
  const review=await run("JSON.parse(localStorage.getItem('sajudang-session')).state.hookReview");
  assert.equal(review.answers.portrait,null);assert.equal(review.answers['0'],reject?false:null);assert.equal(review.answers['2'],null);
  await run("document.querySelectorAll('.hook-chapter')[2].scrollIntoView({block:'center'})");
  const shot=await send('Page.captureScreenshot',{format:'png'});const file=`journey-${index}.png`;fs.writeFileSync(path.join(out,file),Buffer.from(shot.data,'base64'));
  rows.push({...c,reject,intro,example,action,screenshot:file});
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({rows,errors,complete:false,actualCharge:false},null,2));console.log(c.lens+' '+c.choice);
 }
 assert.equal(errors.length,0);
 fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({rows,errors,complete:true,actualCharge:false},null,2));
}finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
