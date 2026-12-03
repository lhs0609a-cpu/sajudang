// Production frontend, isolated synthetic API. Every backend call is intercepted.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict'),measure=require('./experience-viewport.cjs');
const root=path.resolve(process.env.SJD_AUDIT_OUT||'output/full-audit-20261001'),out=path.join(root,process.env.SJD_CONTENT_OUT||'character-browser');fs.mkdirSync(out,{recursive:true});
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
    if(status===200 && /\/v1\/(hook|report)$/.test(u.pathname)){assert.equal(body.speech_version,'character-easy-v1','Character voice marker must survive HTTP'); if(body.cuts) assert.ok(body.cuts.some(c=>c.reader_html),'Report body must be readable');}
    requests.push({method:q.method,path:u.pathname,status,speech_version:body.speech_version});
   }catch(error){errors.push({url:q.url,error:String(error)});}
   try{await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:status,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify(body)).toString('base64')});}catch(error){errors.push(String(error));}finally{inflight--;}
  }
 };
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 await send('Page.enable');await send('Runtime.enable');await send('Fetch.enable',{patterns:[{urlPattern:'*/api/backend/*'},{urlPattern:'*sajudang-api.fly.dev/*'}]});
 let initializer=await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});`});
 const profiles=JSON.parse(fs.readFileSync(path.join(__dirname,'../apps/web/lib/character-profiles.json'),'utf8'));
 const selected=process.env.SJD_LENSES?process.env.SJD_LENSES.split(','):Object.keys(profiles);
 const cases=selected.flatMap(lens=>process.env.SJD_ONLY_REPORT?[{lens,route:'/report/'+lens+'?tab=c3'}]:[{lens,route:'/?step=a7'},{lens,route:'/report/'+lens+'?tab=c3'}]);
 for(const width of [320,390,1366]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});
  for(const {lens,route} of cases){
   await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:initializer.identifier});
   initializer=await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state:{...state,cur:lens},version:0}))});`});
   const start=requests.length;
   try{
    if(route.startsWith('/admin'))await send('Page.addScriptToEvaluateOnNewDocument',{source:"localStorage.setItem('sd.adminkey','local-audit-only');"});
    await send('Page.navigate',{url:base+route});await sleep(2400);
    for(let i=0;i<100&&inflight;i++)await sleep(200);
    if(route==='/legal?tab=refund'){await run("[...document.querySelectorAll('button')].find(b=>b.innerText==='환불정책').click()");await sleep(200);}
    if(/compatibility|taekil/.test(route)){
     await run(`(()=>{const set=(el,value)=>{Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),'value').set.call(el,value);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));};const b=document.querySelector('#partner-birth');if(b){set(b,'1985-03-08');set(document.querySelector('#partner-sex'),'M');document.querySelector('form input[type=checkbox]').click();}else{set(document.querySelector('#candidate-dates'),'2026-10-03, 2026-10-08');}})()`);
     await sleep(100);await run("document.querySelector('form').requestSubmit()");await sleep(1200);for(let i=0;i<100&&inflight;i++)await sleep(200);
    }
    const visible=await run('document.body.innerText');
    if(!route.startsWith('/admin'))await run("document.querySelectorAll('details').forEach(d=>d.open=true)");
    const expanded=await run('document.body.innerText');
    const h=await run("[...document.querySelectorAll('h1,h2,h3')].map(e=>e.innerText)");
    const row={lens,route,width,visible,expanded,headings:h,requests:requests.slice(start),geometry:await run('('+measure.toString()+')()'),rendered_articles:await run("document.querySelectorAll('.fortune-result-list article,.reading-chapter').length")};rows.push(row);
    if(route==='/me'){
     assert.ok(visible.includes('전체 분석 패키지'),'Bundle must have a readable name');
     row.bundle_links=await run("[...document.querySelectorAll('.fortune-order a')].map(a=>a.getAttribute('href'))");
     assert.equal(row.bundle_links.length,7);assert.ok(row.bundle_links.every(h=>h.startsWith('/fortune/result?product=')&&!h.includes('_bundle')));
    }
    if(route.startsWith('/library/'))assert.ok(row.rendered_articles>0,'Saved reading must render, not a login/error page');
    if(route.startsWith('/fortune/result'))assert.ok(row.rendered_articles>0,'Paid calculation must render, not a locked/error state');
    if(route.includes('sinsal_detail'))assert.ok(!/금여은|역마은/.test(expanded),'Broken Korean particle');
    try{const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});const file=`${width}-${rows.length-1}.png`;fs.writeFileSync(path.join(out,file),Buffer.from(shot.data,'base64'));row.screenshot=file;}catch(error){row.screenshot_error=String(error);}
   }catch(error){rows.push({lens,route,width,error:String(error)});}
   fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({environment:'Production frontend + isolated synthetic local API; not end-to-end production account verification',base,rows,errors,complete:false,actualCharge:false},null,2));console.log(width+' '+lens+' '+route);
  }
 }
 fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({environment:'Production frontend + isolated synthetic local API; not end-to-end production account verification',base,rows,errors,complete:true,actualCharge:false},null,2));
}finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
