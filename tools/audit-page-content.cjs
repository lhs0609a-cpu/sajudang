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
 await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});`});
 const products=['daeun_deep','annual_flow','monthly_calendar','sinsal_detail','compatibility','couple_compatibility','taekil'];
 const routes=process.env.SJD_CONTENT_ROUTES?.split('|')||['/?step=a7','/pay?step=d0','/report/pungun?tab=c2','/report/pungun?tab=c3','/summary','/daily','/me','/library/'+fixture.saved_id,'/s/'+fixture.share_token,...products.map(p=>'/fortune/result?product='+p),'/admin','/admin/tower'];
 for(const width of (process.env.SJD_VIEWPORTS?.split(',').map(Number)||[390,1366])){
  await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});
  for(const route of routes){
   if(rows.some(r=>r.route===route&&r.width===width))continue;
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
    if(process.env.SJD_FRAME_CHECK && width===1366){
     const frame=await run("(()=>{const e=document.querySelector('.brand-rail-copy h2');return e?parseFloat(getComputedStyle(e).fontSize):null})()");
     if(frame!==null)assert.equal(frame,22);
    }
    if(process.env.SJD_IMAGE_CHECK){
     const images=await run(`(async()=>{const list=[...document.querySelectorAll('.reading-speaker img')].filter(e=>e.getBoundingClientRect().top<900);for(const e of list)e.loading='eager';await Promise.race([Promise.all(list.map(e=>e.decode().catch(()=>null))),new Promise(r=>setTimeout(r,5000))]);return list.map(e=>({src:e.currentSrc,width:e.naturalWidth,complete:e.complete}));})()`);
     assert.ok(images.every(e=>e.complete&&e.width>0),JSON.stringify(images));
    }
    if(process.env.SJD_PRIORITY_CHECK){
     const priority=await run(`(()=>{const e=document.querySelector('.reading-evidence>summary,.reading-calculation>summary,.reading-reason>summary,.hook-evidence>summary');if(!e)return null;const s=getComputedStyle(e);return {fontSize:parseFloat(s.fontSize),color:s.color,background:s.backgroundColor,filter:s.filter,minHeight:parseFloat(s.minHeight)};})()`);
     if(priority){assert.ok(priority.fontSize<=14);assert.equal(priority.background,'rgba(0, 0, 0, 0)');assert.equal(priority.filter,'none');assert.ok(priority.minHeight>=44);}
    }
    if(process.env.SJD_STORY_CHECK && route==='/pay?step=d0'){
     const layout=await run(`(()=>{const root=document.querySelector('.free-reading-story');const first=root?.querySelector('article p');const chapters=[...document.querySelectorAll('[data-free-chapter]')];return {firstY:first?.getBoundingClientRect().top,chapters:chapters.length,hidden:chapters.some(c=>{for(let p=c.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS'&&!p.open)return true;return c.tagName==='DETAILS';}),openOffers:root?.querySelectorAll('.reading-continuation details[open]').length,offers:root?.querySelectorAll('.reading-continuation').length,bodyLength:root?.innerText.length};})()`);
     assert.equal(layout.chapters,3);assert.equal(layout.hidden,false);
     assert.ok(layout.firstY<520,'Interpretation must start in the first mobile viewport: '+JSON.stringify(layout));
     assert.equal(layout.openOffers,0);assert.ok(layout.offers>=1);assert.ok(layout.bodyLength>1800);
    }
    if(process.env.SJD_READING_CASE==='salary-rest'){
     assert.ok(visible.includes('수입을 늘리는'),route+' must preserve income goal');
     assert.ok(/쉬고 싶|쉬어도/.test(visible),route+' must preserve rest answer');
     assert.ok(!visible.includes('아직 세부 상황을 듣지 못'),route+' lost stored answers');
     assert.ok(!visible.includes('오늘 해볼 일 하나'),route+' unexpectedly assigned work');
     assert.equal(await run("document.querySelectorAll('.practice-mission').length"),0,route+' must not show a task card');
    }
    if(process.env.SJD_VISIBLE_CUTS && route==='/pay?step=d0'){
     const counts=await run(`(()=>{const root=document.querySelector('[aria-label="무료 해석과 계산 근거"]');return {declared:Number(root?.dataset.additionalFreeCount),actual:root?.querySelectorAll(':scope>.blk').length};})()`);
     assert.equal(counts.declared,counts.actual,'Listed count must match rendered additional readings');
     assert.ok(counts.actual>0);
     for(let index=0;index<counts.actual;index++){
      await run(`document.querySelectorAll('[data-free-cut]')[${index}].scrollIntoView({block:'start'})`);await sleep(200);
      const reading=await run(`(()=>{const e=document.querySelectorAll('[data-free-cut]')[${index}];const hidden=[];for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);if(Number(s.opacity)<.9||s.display==='none'||s.visibility!=='visible')hidden.push({tag:p.tagName,class:p.className,opacity:s.opacity});}return {id:e.dataset.freeCut,text:e.innerText,hidden,height:e.getBoundingClientRect().height};})()`);
      assert.equal(reading.hidden.length,0,JSON.stringify(reading));assert.ok(reading.text.length>80);assert.ok(reading.height>0);
      const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
      fs.writeFileSync(path.join(out,`${width}-cut-${index}.png`),Buffer.from(shot.data,'base64'));
     }
     await run('window.scrollTo(0,0)');await sleep(200);
    }
    if(process.env.SJD_PRIORITY_CHECK){
     const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
     fs.writeFileSync(path.join(out,`${width}-${Buffer.from(route).toString('hex')}-default.png`),Buffer.from(shot.data,'base64'));
    }
    if(!route.startsWith('/admin'))await run("document.querySelectorAll('details').forEach(d=>d.open=true)");
    const expanded=await run('document.body.innerText');
    const h=await run("[...document.querySelectorAll('h1,h2,h3')].map(e=>e.innerText)");
    const row={route,width,visible,expanded,headings:h,requests:requests.slice(start),geometry:await run('('+measure.toString()+')()'),rendered_articles:await run("document.querySelectorAll('.fortune-result-list article,.reading-chapter').length")};rows.push(row);
    if(route==='/me'){
     assert.ok(visible.includes('전체 분석 패키지'),'Bundle must have a readable name');
     row.bundle_links=await run("[...document.querySelectorAll('.fortune-order a')].map(a=>a.getAttribute('href'))");
     assert.equal(row.bundle_links.length,7);assert.ok(row.bundle_links.every(h=>h.startsWith('/fortune/result?product=')&&!h.includes('_bundle')));
    }
    if(route.startsWith('/library/'))assert.ok(row.rendered_articles>0,'Saved reading must render, not a login/error page');
    if(route.startsWith('/fortune/result'))assert.ok(row.rendered_articles>0,'Paid calculation must render, not a locked/error state');
    if(route.includes('sinsal_detail'))assert.ok(!/금여은|역마은/.test(expanded),'Broken Korean particle');
    if(process.env.SJD_PRIORITY_CHECK)row.screenshot=`${width}-${Buffer.from(route).toString('hex')}-default.png`;
    else try{const shot=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});const file=`${width}-${rows.length-1}.png`;fs.writeFileSync(path.join(out,file),Buffer.from(shot.data,'base64'));row.screenshot=file;}catch(error){row.screenshot_error=String(error);}
    if(process.env.SJD_STORY_CHECK && route==='/pay?step=d0'){
     await run("document.querySelector('.reading-continuation button').click()");await sleep(1400);for(let i=0;i<100&&inflight;i++)await sleep(100);
     row.offerNavigation=await run('location.pathname+location.search');
     assert.ok(row.offerNavigation.startsWith('/pay?step=d1&direct=1&tier='));
     assert.ok(!requests.slice(start).some(r=>/pay\/(confirm|sub\/charge)/.test(r.path)),'Price link must not confirm payment');
    }
   }catch(error){rows.push({route,width,error:String(error)});}
   fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({environment:'Production frontend + isolated synthetic local API; not end-to-end production account verification',rows,errors,complete:false,actualCharge:false},null,2));console.log(width+' '+route);
  }
 }
 fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({environment:'Production frontend + isolated synthetic local API; not end-to-end production account verification',rows,errors,complete:true,actualCharge:false},null,2));
}finally{ws?.close();browser.kill();}
})().catch(e=>{console.error(e);process.exitCode=1;});
