// Read the deployed site with synthetic input; stop before submitting payment.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'output/first-reading-audit-20261013'),origin=process.argv[3]||'https://saju.megaload.co.kr';
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-persuasion-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
  '--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 let ws;
 try {
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(origin+'/api/backend/v1/chart',{method:'POST',headers:{'Content-Type':'application/json','Origin':origin},body:JSON.stringify(birth)});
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
   pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});
   ws.send(JSON.stringify({id,method,params}));
  });
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<150;i++){if(await run(expression))return;await pause(200)}throw Error('Timed out: '+label)};
  const shot=async name=>fs.writeFileSync(path.join(out,name),Buffer.from((await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
  await send('Page.enable');await send('Runtime.enable');let init;
  async function load(width,lens='pungun',rest=false,concern='money',topic={choice:'pay',choice3:'earn'}){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,...topic,...(rest?{choice5:'pause'}:{})}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`window.__focusCalls=[];const oldFocus=HTMLElement.prototype.focus;HTMLElement.prototype.focus=function(...args){window.__focusCalls.push({tag:this.tagName,id:this.id,at:performance.now()});return oldFocus.apply(this,args)};localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('.free-reading-journey')",'free reading');
  }
  fs.mkdirSync(out,{recursive:true});
  for(const width of [320,390,1366]){
   const titles=[];
   for(const [concern,topic] of [['money',{choice:'pay',choice3:'earn'}],['work',{choice:'exam'}],['love',{}]]){
    await load(width,'pungun',false,concern,topic);
    await until("!!document.querySelector('#free-reading-choice')",'new free continuation');
    await send('Page.navigate',{url:origin+'/?step=a7'});
    await until("document.querySelectorAll('[data-complete-first-reading]').length===3",'three first readings');
    await pause(500);
    const title=await run("document.querySelector('[data-complete-first-reading] h3').textContent");titles.push(title);
    assert.equal(await run("document.querySelectorAll('.teaser-mask').length"),0);
    const links=await run("Array.from(document.querySelectorAll('.teaser-answer-link')).map(a=>a.getAttribute('href'))");
    assert.equal(new Set(links).size,3);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    await shot(`${width}-${concern}-first.png`);
    for(let i=0;i<links.length;i++){
     if(i){await send('Page.navigate',{url:origin+'/?step=a7'});await until("document.querySelectorAll('.teaser-answer-link').length===3",'return first');}
     await run(`document.querySelectorAll('.teaser-answer-link')[${i}].click()`);
     const anchor=links[i].split('#')[1];
     try{await until(`document.activeElement?.id===${JSON.stringify(anchor)}`,'continuation focused '+anchor);}catch(error){
      console.log(await run(`JSON.stringify({url:location.href,focusCalls:window.__focusCalls,active:document.activeElement?.outerHTML.slice(0,200),target:document.getElementById(${JSON.stringify(anchor)})?.outerHTML.slice(0,250),top:document.getElementById(${JSON.stringify(anchor)})?.getBoundingClientRect().top})`));throw error;
     }
     assert.equal(await run('location.hash'),'#'+anchor);
     await pause(700);
     const position=await run(`document.getElementById(${JSON.stringify(anchor)}).getBoundingClientRect().top`);
     const expectedTop=await run(`parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)+parseFloat(getComputedStyle(document.getElementById(${JSON.stringify(anchor)})).scrollMarginTop)`);
     assert.ok(position>=0&&Math.abs(position-expectedTop)<2,'anchor did not respect header clearance: '+JSON.stringify({position,expectedTop}));
     assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
     if(concern==='money')await shot(`${width}-${anchor}.png`);
    }
    await run("document.querySelector('.free-practice-link').click()");
    await until("document.querySelector('#free-reading-practice')?.open && document.activeElement?.id==='free-reading-practice'",'free worksheet opened');
    checks.push({width,concern,title,threeDistinctDestinations:true,answerAtArrival:true,worksheetOpened:true,noOverflow:true});
   }
   assert.equal(new Set(titles).size,3,'same first headline across concerns');
   await send('Page.navigate',{url:origin+'/report/pungun?tab=c2#free-reading-reason'});
   await until("location.pathname==='/report/pungun' && document.activeElement?.id==='free-reading-reason'",'report continuation anchor');
   await run("document.querySelector('.free-practice-link').click()");
   await until("document.querySelector('#free-reading-practice')?.open && document.activeElement?.id==='free-reading-practice'",'report worksheet anchor');
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'first-to-free-browser.json'),JSON.stringify({origin,checks,errors,actualPaymentExecuted:false},null,2));
  console.log('9 first-reading journeys and 27 distinct answer arrivals passed; 3 viewport widths; worksheet anchors open.');
 } finally {if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
