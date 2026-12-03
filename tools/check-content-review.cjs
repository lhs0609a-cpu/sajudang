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
let ws;const rows=[],errors=[],requests=[];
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

 await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sd.adminkey','local-audit-only');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});`});
 await send('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:true});
 await send('Page.navigate',{url:base+'/admin'});
 for(let i=0;i<150;i++){if(await run("!!document.querySelector('#content-page')"))break;await sleep(200);}
 assert.equal(await run("document.querySelectorAll('.content-review fieldset').length"),13);
 for(const id of ['direct_address','substance','visual_priority'])assert.ok(await run(`!!document.querySelector('#content-status-${id}')`));
 assert.ok((await run("document.querySelector('.content-review-notice').innerText")).includes('미검토'));
 await run(`(()=>{const set=(el,value)=>{Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),'value').set.call(el,value);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));};window.reviewSet=set;set(document.querySelector('#content-page'),'a7');})()`);await sleep(200);
 await run(`(()=>{const inputs=document.querySelectorAll('.content-review form input');reviewSet(inputs[0],'풍운도령');reviewSet(inputs[1],'부동산');reviewSet(inputs[2],'시험 검토자');reviewSet(document.querySelector('.content-review form textarea'),'상황 선택 없음 / 첫 방문 / 무료');reviewSet(document.querySelector('#content-status-clarity'),'fail');reviewSet(document.querySelector('#content-evidence-clarity'),'시험 자료의 모호한 문장을 읽고도 다음 행동을 이해하지 못했습니다.');})()`);await sleep(200);
 const hasUnits=await run("!!document.querySelector('.content-review input[type=checkbox]')");
 if(hasUnits){await run("reviewSet(document.querySelectorAll('.content-review-fields select')[1],'expert');document.querySelector('.content-review input[type=checkbox]').click()");await sleep(200);}
 await run("document.querySelector('.content-review form').requestSubmit()");
 for(let i=0;i<150;i++){if((await run("document.querySelector('.content-review').innerText")).includes('저장했습니다'))break;await sleep(200);}
 let body=await run("document.querySelector('.content-review').innerText");assert.ok(body.includes('저장했습니다 · 수정 필요'));
 for(let i=0;i<150&&inflight;i++)await sleep(200);
 await send('Page.reload');await sleep(1500);
 for(let i=0;i<150;i++){if(await run("!!document.querySelector('#content-page')"))break;await sleep(200);}
 assert.ok((await run("document.querySelector('.content-review-notice').innerText")).includes('수정 필요 1개'));
 await run("reviewSet=undefined");
 await run(`(()=>{const el=document.querySelector('#content-page');Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),'value').set.call(el,'a7');el.dispatchEvent(new Event('change',{bubbles:true}));})()`);await sleep(200);
 await run("document.querySelectorAll('.content-review details').forEach(d=>d.open=true)");
 body=await run("document.querySelector('.content-review').innerText");assert.ok(body.includes('시험 검토자'));assert.ok(body.includes('시험 자료의 모호한 문장'));
 if(hasUnits)assert.ok(body.includes('사주 해석자 검토로 기록'));
 for(const width of [390,1366]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});
  await run("document.querySelector('#content-review').scrollIntoView({block:'start'})");await sleep(400);
  const geometry=await run('('+measure.toString()+')()');assert.equal(geometry.overflow,false);
  const shot=await send('Page.captureScreenshot',{format:'png'});const file=`content-review-${width}.png`;fs.writeFileSync(path.join(out,file),Buffer.from(shot.data,'base64'));rows.push({width,geometry,screenshot:file});
 }
 for(let i=0;i<150&&inflight;i++)await sleep(200);
 assert.ok(requests.some(r=>r.method==='POST'&&r.path.endsWith('/content-review')&&r.status===200));
 assert.ok(!requests.some(r=>r.path.endsWith('/content-review')&&r.status!==200));
 fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({rows,errors,requests,complete:true,savedSyntheticReview:true,actualProductionWrite:false},null,2));
 console.log('Content review: 13 criteria, fail + pending cannot pass, persisted after reload, 390/1366 verified');
}finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
