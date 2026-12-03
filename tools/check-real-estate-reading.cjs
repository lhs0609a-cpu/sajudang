// Verify the housing hook and free reading in a browser without payment actions.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process');
const base=process.env.SJD_QA_BASE||'http://127.0.0.1:3066';
const out=path.resolve(process.env.SJD_QA_OUTPUT||'output/real-estate-reading');
const pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=22500+Math.floor(Math.random()*300);
const errors=[],checks=[];
async function request(route,body){
  const response=await fetch(base+'/api/backend'+route,{method:body?'POST':'GET',headers:{origin:base,'content-type':'application/json'},body:body?JSON.stringify(body):undefined,signal:AbortSignal.timeout(30000)});
  assert.equal(response.status,200,route);return response.json();
}
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const chart=await request('/v1/chart',birth);
  const forbidden=['게으른 자리가','욱할 때','단톡방','시작할 자신보다'];
  const hook=await request('/v1/hook',{chart_id:chart.chart_id,lens_id:'pungun',concern:'real_estate'});
  assert.equal(hook.segments[0].label,'부동산에서 먼저 볼 조건');
  assert.ok(hook.segments.every(s=>forbidden.every(word=>!s.reader_html.includes(word))));
  checks.push('housing_hook_api');
  const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-housing-'+Date.now())}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
  let ws;
  try{
    let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break;}catch{}await pause(100);}
    ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
    await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
    let seq=0;const pending=new Map();
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;const timer=setTimeout(()=>{pending.delete(id);reject(Error(method+' timeout'));},20000);pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));});
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p){clearTimeout(p.timer);m.error?p.reject(Error(m.error.message)):p.resolve(m.result);}}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);};
    const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
    const until=async expression=>{for(let i=0;i<100;i++){if(await run(`Boolean(${expression})`))return;await pause(200);}throw Error('Not ready: '+expression);};
    const state={admin:false,adminSet:true,chartId:chart.chart_id,features:chart.features,cur:'pungun',concern:'real_estate',concernSet:true,topicPick:null,hookReview:null,...birth,hourKnown:false,city:'서울',sexSet:true,tier:'free'};
    await send('Page.enable');await send('Runtime.enable');
    await send('Page.addScriptToEvaluateOnNewDocument',{source:`sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});`});
    for(const width of [390,1366]){
      await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});
      await send('Page.navigate',{url:base+'/?step=a7'});
      await until("document.body.innerText.includes('부동산에서 먼저 볼 조건')");
      await pause(600);
      let visible=await run('document.body.innerText');
      assert.ok(forbidden.every(word=>!visible.includes(word)));
      assert.ok(visible.includes('주거 비용'));
      await run("document.querySelector('.hook-chapter').scrollIntoView({block:'start'})");
      await pause(200);
      const shot=await send('Page.captureScreenshot',{format:'png'});
      fs.writeFileSync(path.join(out,`housing-hook-${width}.png`),Buffer.from(shot.data,'base64'));
      checks.push(`housing_hook_browser_${width}`);
      await run("[...document.querySelectorAll('button')].find(b=>b.innerText.includes('응답 없이 무료 핵심')).click()");
      await until("document.querySelector('.free-reading-detail') && document.querySelector('.practice-mission')");
      visible=await run('document.body.innerText');
      assert.ok(forbidden.every(word=>!visible.includes(word)));
      assert.ok(visible.includes('주거 비용'));
      checks.push(`housing_free_reading_${width}`);
      await run("document.querySelector('.free-reading-detail details').open=true;document.querySelector('.free-reading-detail').scrollIntoView({block:'start'})");
      await pause(200);
      const free=await send('Page.captureScreenshot',{format:'png'});
      fs.writeFileSync(path.join(out,`housing-free-${width}.png`),Buffer.from(free.data,'base64'));
    }
    assert.deepEqual(errors,[]);
    fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({base,checks,errors,complete:true,actualCharge:false},null,2));
    console.log(JSON.stringify({passed:checks.length,errors:errors.length}));
  }finally{ws?.close();browser.kill();}
})().catch(error=>{fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({base,checks,errors,complete:false,error:String(error)},null,2));console.error(error);process.exitCode=1;});
