// Local-only reading regression check. No payment requests.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const assert=require('node:assert/strict'),{spawn}=require('node:child_process');
const origin='http://127.0.0.1:3140',out=path.resolve('output/dropoff-detail-20261019/fixes-browser');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-reading95-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 let ws;
 try{
  fs.mkdirSync(out,{recursive:true});
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(origin+'/api/backend/v1/chart',{method:'POST',headers:{'Content-Type':'application/json',Origin:origin},body:JSON.stringify(birth),signal:AbortSignal.timeout(60000)});
  assert.ok(response.ok);const chart=await response.json();
  const portFile=path.join(profile,'DevToolsActivePort');
  for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
  const port=fs.readFileSync(portFile,'utf8').split('\n')[0];
  const tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let seq=0;const pending=new Map(),errors=[],checks=[];
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails)};
  const send=(method,params={})=>new Promise((resolve,reject)=>{
   const id=++seq,timer=setTimeout(()=>reject(Error(method+' timeout')),60000);
   pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}));
  });
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<240;i++){if(await run(expression))return;await pause(250)}fs.writeFileSync(path.join(out,'failure.json'),JSON.stringify({label,body:await run('document.body.innerText'),errors},null,2));throw Error('Timed out: '+label)};
  const shot=async name=>fs.writeFileSync(path.join(out,name),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await send('Page.enable');await send('Runtime.enable');
  const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:'pungun',concern:'money',concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,topicPick:{chartId:chart.chart_id,lensId:'pungun',concern:'money',choice3:'keep'}};
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`if(!localStorage.getItem('sajudang-session'))localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`});

  // Only read operations and injected failures. Never click a payment button.
  const measure=()=>run(`(()=>{const visible=e=>!e.closest('details:not([open])')&&e.getClientRects().length;const pos=e=>e?Math.round(e.getBoundingClientRect().top+scrollY):null;const offer=document.querySelector('.reading-paid-next');return {height:innerHeight,width:innerWidth,pageHeight:document.documentElement.scrollHeight,offerTop:pos(offer),priceButtonTop:pos(offer?.querySelector('button')),comparisonOpen:document.querySelector('.free-reading-comparison')?.open,visibleButtonsBeforeOffer:offer?Array.from(document.querySelectorAll('button')).filter(e=>visible(e)&&(e.compareDocumentPosition(offer)&Node.DOCUMENT_POSITION_FOLLOWING)).length:null,brokenAnchors:Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(h.slice(1))),text:document.body.innerText}})()`);
  for(const width of [320,390,1366]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:800,deviceScaleFactor:1,mobile:width<600});
    await send('Page.navigate',{url:origin+'/?step=a7'});
    await until("document.querySelectorAll('[data-complete-first-reading]').length===3",'first');
    const first=await run(`(()=>{const a=document.querySelector('.first-reading-preview > .btn');return {pageHeight:document.documentElement.scrollHeight,continueTop:Math.round(a.getBoundingClientRect().top+scrollY),cards:Array.from(document.querySelectorAll('.first-reading-preview-card')).map(e=>Math.round(e.getBoundingClientRect().height))}})()`);
    await run("document.querySelector('.first-reading-preview > .btn').click()");
    await until("!!document.querySelector('.reading-paid-next')",'unanswered offer');
    await pause(1000);await until("!!document.querySelector('.reading-paid-next')",'settled unanswered offer');
    const free=await measure();
    await run("document.querySelector('.free-reading-comparison').open=true");
    const comparison=await measure();
    await run("document.querySelector('.free-reading-comparison').scrollIntoView({block:'start'})");await shot(width+'-comparison.png');
    await run("document.querySelector('.free-reading-comparison').open=false;document.querySelector('[data-current-problem-form] [role=group] button').click()");
    await until("document.querySelectorAll('[data-current-problem-form] [role=group]').length===2",'reasons');
    // A user's answer stays usable while the report service fails.
    await run("window.auditFetch=window.fetch;window.fetch=(url,init)=>String(url).includes('/v1/report')?Promise.resolve(new Response(JSON.stringify({detail:'audit forced report failure'}),{status:503,headers:{'Content-Type':'application/json'}})):window.auditFetch(url,init);document.querySelectorAll('[data-current-problem-form] [role=group]')[1].querySelector('button').click()");
    await until("document.querySelector('.free-reading-journey').innerText.includes('문제가 생겼습니다')",'refresh failed');
    const failure=await measure();
    failure.answerVisible=await run("!!document.querySelector('[data-current-problem-result=a]')");
    await run("document.querySelector('.free-reading-journey').scrollIntoView({block:'start'})");await shot(width+'-refresh-failure.png');
    await run("window.fetch=window.auditFetch;Array.from(document.querySelectorAll('.free-reading-journey button')).find(b=>b.textContent==='다시 연결하기').click()");
    await until("!!document.querySelector('.reading-paid-next')",'retry recovered');
    const selected=await measure();
    const selectedQuestion=await run("document.querySelector('.reading-paid-next h3').textContent");
    await run("document.querySelector('.reading-paid-next button').click()");
    await until("!!document.querySelector('.checkout-jump')",'price');
    const price=await measure();
    price.questionPreserved=await run(`document.querySelector('h1').textContent.replace('무엇이겠소?','무엇일까요?')===${JSON.stringify(selectedQuestion)}`);
    assert.equal(price.questionPreserved,true);price.termsTop=await run("Math.round(document.getElementById('checkout-terms').getBoundingClientRect().top+scrollY)");
    price.disabledButtons=await run("Array.from(document.querySelectorAll('button:disabled')).map(e=>e.textContent.trim())");
    await shot(width+'-price.png');
    await send('Page.navigate',{url:origin+'/pay?step=d0'});
    await until("!!document.querySelector('.reading-paid-next')",'back');
    // A fresh browser with unavailable intent storage cannot restore the chosen question.
    await run("Object.keys(sessionStorage).filter(k=>k.startsWith('sd.checkout')||k==='sd.reading-intent').forEach(k=>sessionStorage.removeItem(k));window.auditSetItem=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='sd.reading-intent')throw new DOMException('audit denied','QuotaExceededError');return window.auditSetItem.call(this,k,v)};document.querySelector('.reading-paid-next button').click()");
    await until("!!document.querySelector('.checkout-jump')",'storage fallback');
    const storage=await measure();
    storage.questionPreserved=await run(`document.querySelector('h1').textContent.replace('무엇이겠소?','무엇일까요?')===${JSON.stringify(selectedQuestion)}`);
    storage.extraProductSelection=await run("!!document.querySelector('#pricelist')&&!document.querySelector('.checkout-jump')");
    assert.equal(storage.questionPreserved,true);assert.equal(storage.extraProductSelection,false);await shot(width+'-intent-storage-failure.png');
    await run("Storage.prototype.setItem=window.auditSetItem");
    await send('Page.navigate',{url:origin+'/pay?step=d0'});
    await until("!!document.querySelector('[data-current-problem-form]')",'reset');
    await run("Array.from(document.querySelectorAll('[data-current-problem-form] button')).find(b=>b.textContent.includes('답 지우기')).click()");
    checks.push({width,first,free,comparison,failure,selected,price,storage});
  }
  const faultChecks=[];
  for(const [stage,path,url,needle] of [
    ['first','/v1/hook','/?step=a7','免费'],
    ['free','/v1/report','/pay?step=d0','audit initial failure']
  ]){
    const injected=await send('Page.addScriptToEvaluateOnNewDocument',{source:`window.auditOriginalFetch=window.fetch;window.fetch=(url,init)=>String(url).includes(${JSON.stringify(path)})?Promise.resolve(new Response(JSON.stringify({detail:'audit initial failure'}),{status:503,headers:{'Content-Type':'application/json'}})):window.auditOriginalFetch(url,init)`});
    await send('Page.navigate',{url:origin+url});
    await until("document.body.innerText.includes('audit initial failure')",stage+' initial error');
    const failed=await measure();
    await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:injected.identifier});
    await run("window.fetch=window.auditOriginalFetch;Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='무료 해석 다시 불러오기').click()");
    await until(stage==='first'?"document.querySelectorAll('[data-complete-first-reading]').length===3":"!!document.querySelector('.reading-paid-next')",stage+' recovered');
    faultChecks.push({stage,errorVisible:true,retryRecovered:true,failed});
  }
  await run("window.auditOriginalFetch=window.fetch;window.fetch=(url,init)=>String(url).includes('/v1/pay/peek')?Promise.resolve(new Response(JSON.stringify({detail:'audit preview failure'}),{status:503,headers:{'Content-Type':'application/json'}})):window.auditOriginalFetch(url,init);document.querySelector('.reading-paid-next button').click()");
  await until("document.body.innerText.includes('audit preview failure')",'preview failure');
  const previewFailure=await measure();
  previewFailure.loadingMessageAlongsideFailure=await run("document.querySelector('.checkout-reveal').innerText.includes('불러오고 있어요')");
  assert.equal(previewFailure.loadingMessageAlongsideFailure,false);faultChecks.push({stage:'preview',...previewFailure});
  await shot('preview-failure.png');
  fs.writeFileSync(path.join(out,'findings.json'),JSON.stringify({checks,faultChecks,errors,actualPaymentExecuted:false},null,2));
  console.log(JSON.stringify(checks.map(c=>({width:c.width,firstContinueTop:c.first.continueTop,freeOfferTop:c.free.offerTop,comparisonOfferTop:c.comparison.offerTop,refreshFailureHidesOffer:c.failure.offerTop===null,storageLosesQuestion:!c.storage.questionPreserved,storageNeedsSelection:c.storage.extraProductSelection,termsTop:c.price.termsTop}))));
 }finally{if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
