// Local-only reading regression check. No payment requests.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const assert=require('node:assert/strict'),{spawn}=require('node:child_process');
const origin='http://127.0.0.1:3140',out=path.resolve('output/core-reading-improvements-20261019/browser');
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

  for(const width of [320,390,1366]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('.free-reading-comparison') && !!document.querySelector('.free-reading-journey')",'free loaded');
   await pause(1500);
   const base=await run(`({
    brokenAnchors:Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>({label:a.textContent.trim(),href:a.getAttribute('href')})).filter(a=>a.href.length>1&&!document.getElementById(decodeURIComponent(a.href.slice(1)))),
    notePresent:!!document.getElementById('self-knowledge-note'),
    mainOfferPresent:!!document.querySelector('.reading-paid-next'),
    overflow:document.documentElement.scrollWidth>innerWidth
   })`);
   await run("document.querySelector('.free-reading-comparison > summary').click()");
   const afterRead=await run("({comparisonArticles:document.querySelectorAll('.free-reading-comparison article').length,mainOfferPresent:!!document.querySelector('.reading-paid-next')})");
   await run("document.querySelector('.free-reading-journey').scrollIntoView({block:'start'})");await shot(`${width}-unanswered-footer.png`);
   await run("document.querySelector('[data-current-problem-form] [role=group] button').click()");
   await until("document.querySelectorAll('[data-current-problem-form] [role=group]').length===2",'reasons');
   await run("document.querySelectorAll('[data-current-problem-form] [role=group]')[1].querySelector('button').click()");
   await until("!!document.querySelector('.reading-paid-next')",'selected offer');
   const selected=await run("({text:document.querySelector('[data-current-problem-result]').innerText,offer:document.querySelector('.reading-paid-next').innerText,buttonsBeforeOffer:Array.from(document.querySelectorAll('button')).filter(b=>b.getClientRects().length&&(b.compareDocumentPosition(document.querySelector('.reading-paid-next'))&Node.DOCUMENT_POSITION_FOLLOWING)).length})");
   await run("document.querySelector('.reading-paid-next').scrollIntoView({block:'start'})");await shot(`${width}-selected-offer.png`);
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("!!document.querySelector('.checkout-jump')",'price page');
   const checkout=await run("({url:location.href,text:document.body.innerText})");
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('[data-current-problem-result=a]')",'restored');
   await run("document.querySelector('.reading-feedback-options').parentElement.open=true");
   await run("Array.from(document.querySelectorAll('.reading-feedback-options button')).find(b=>b.textContent==='내 경험과 달라요').click()");
   await until("document.querySelector('[data-current-problem-result=a]').innerText.includes('제외했습니다')",'mismatch preserves selected reason');
   const mismatch=await run("({replyPresent:document.body.innerText.includes('맞지 않는 관점은 제외했습니다'),result:document.querySelector('[data-current-problem-result]').innerText,feedbackPresent:!!document.querySelector('.reading-feedback-options')})");
   await run("Array.from(document.querySelectorAll('[data-current-problem-form] button')).find(b=>b.textContent.includes('답 지우기')).click()");
   await run("window.originalSetItem=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k.startsWith('sd.self.'))throw new DOMException('audit storage denied','QuotaExceededError');return window.originalSetItem.call(this,k,v)};document.querySelector('[data-current-problem-form] [role=group] button').click()");
   const storage=await run("({failureNoticeVisible:document.body.innerText.includes('저장하지 못했습니다'),selectedVisible:!!document.querySelector('[data-current-problem-form] button[aria-pressed=true]')})");
   await run("Storage.prototype.setItem=window.originalSetItem;Array.from(document.querySelectorAll('[data-current-problem-form] button')).find(b=>b.textContent.includes('답 지우기')).click()");
   assert.deepEqual(base.brokenAnchors,[]);assert.equal(base.notePresent,true);assert.equal(base.overflow,false);
   assert.equal(afterRead.mainOfferPresent,true);assert.ok(afterRead.comparisonArticles>=4);
   assert.equal(mismatch.replyPresent,true);assert.equal(mismatch.feedbackPresent,true);
   assert.equal(storage.failureNoticeVisible,true);assert.equal(storage.selectedVisible,true);
   assert.ok(selected.text.includes('내 사주에서 제안하는 비교 관점'));
   await run("location.hash='free-period'");
   await until("document.querySelector('#free-period details').open",'period anchor opens content');
   assert.ok(await run("document.querySelectorAll('#free-period article').length>0"));
   await run("location.hash='self-knowledge-note'");
   await until("document.querySelector('#self-knowledge-note details').open",'note anchor opens editor');
   await run("const t=document.querySelector('#self-knowledge-note textarea');Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(t,'private local QA note');t.dispatchEvent(new Event('input',{bubbles:true}))");
   await run("document.querySelector('#self-knowledge-note button').click()");
   await send('Page.reload');
   await until("document.querySelector('#self-knowledge-note textarea')?.value==='private local QA note'",'note persists');
   await run("document.querySelectorAll('#self-knowledge-note button')[1].click()");
   await until("document.querySelector('#self-knowledge-note textarea')?.value===''",'note deletes');
   checks.push({width,base,afterRead,selected,checkout,mismatch,storage});
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'findings.json'),JSON.stringify({origin,checks,errors,actualPaymentExecuted:false},null,2));
  console.log(JSON.stringify(checks.map(c=>({width:c.width,brokenAnchors:c.base.brokenAnchors,unansweredMainOffer:c.afterRead.mainOfferPresent,mismatchReplyPresent:c.mismatch.replyPresent,buttonsBeforeOffer:c.selected.buttonsBeforeOffer}))));
 }finally{if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
