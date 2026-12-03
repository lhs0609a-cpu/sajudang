// Exercise compiled Next pages through browser interception. No web server is
// launched. Files stay in the build/public roots; API uses loopback review data.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawn}=require('node:child_process'),assert=require('node:assert/strict');
const root=path.resolve('apps/web'),build=path.join(root,'.next-reading-value');
const out=path.resolve('output/reading-value-20261006'),api='http://127.0.0.1:8056';
const origin='http://127.0.0.1:3046',pause=ms=>new Promise(r=>setTimeout(r,ms));
const port=24276,errors=[],checks=[];
const apiServer=spawn(path.join(process.env.LOCALAPPDATA,'Programs/Python/Python311/python.exe'),['-X','utf8',path.resolve('tools/serve-free-consultation-review.py')],{env:{...process.env,FREE_REVIEW_PORT:'8056'},windowsHide:true,stdio:'ignore'});
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',[
 '--headless=new','--no-first-run',`--remote-debugging-port=${port}`,
 `--user-data-dir=${path.join(os.tmpdir(),'sjd-free-app-'+Date.now())}`,'about:blank'
],{windowsHide:true,stdio:'ignore'});
(async()=>{
 let ws,failRelay=false;
 try{
  let ready=false;for(let i=0;i<100;i++){try{if((await fetch(api+'/health')).ok){ready=true;break}}catch{}await pause(100)}assert.ok(ready,'review API ready');
  const birth={year:1993,month:11,day:25,hour:null,minute:null,sex:'F',hour_known:false,birth_city:'서울'};
  const response=await fetch(api+'/v1/chart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(birth)});
  assert.ok(response.ok);const chart=await response.json();
  let tabs;for(let i=0;i<100;i++){try{tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(tabs.some(t=>t.type==='page'))break}catch{}await pause(100)}
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let sequence=0;const pending=new Map();
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence,timer=setTimeout(()=>reject(Error(method+' timeout')),60000);pending.set(id,{resolve:r=>{clearTimeout(timer);resolve(r)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}))});
  ws.onmessage=async e=>{
   const m=JSON.parse(e.data);
   if(m.id){const p=pending.get(m.id);pending.delete(m.id);if(p)m.error?p.reject(m.error):p.resolve(m.result)}
   if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails);
   if(m.method!=='Fetch.requestPaused')return;
   const req=m.params.request,u=new URL(req.url);let status=200,type='text/plain',body=Buffer.from('');
   try{
    if(u.origin!==origin){status=204}
    else if(u.pathname==='/api/sales-status'){type='application/json';body=Buffer.from(JSON.stringify({ready:false,reason:'gateway_setup'}))}
    else if(u.pathname.startsWith('/api/backend/')){
     type='application/json';
     if(failRelay&&u.pathname.endsWith('/relay/consume')){status=503;body=Buffer.from(JSON.stringify({detail:'검증용 일시 오류'}))}
     else{
      const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search,{method:req.method,headers:{'Content-Type':'application/json'},body:['GET','HEAD'].includes(req.method)?undefined:req.postData,signal:AbortSignal.timeout(60000)});
      status=r.status;body=Buffer.from(await r.arrayBuffer());
     }
    }else{
     let base,file;
     if(u.pathname==='/_next/image' && u.searchParams.get('url')?.startsWith('/')){base=path.join(root,'public');file=path.resolve(base,'.'+u.searchParams.get('url'))}
     else if(u.pathname.startsWith('/_next/static/')){base=path.join(build,'static');file=path.resolve(base,decodeURIComponent(u.pathname.slice('/_next/static/'.length)))}
     else if(['/pay','/lobby','/'].includes(u.pathname)){
      base=path.join(build,'server/app');const name=u.pathname==='/'?'index':u.pathname.slice(1);
      file=path.join(base,name+(req.headers.RSC==='1'||u.searchParams.has('_rsc')?'.rsc':'.html'));
     }else{base=path.join(root,'public');file=path.resolve(base,'.'+decodeURIComponent(u.pathname))}
     assert.ok(file.startsWith(base+path.sep),'file outside review root');
     if(fs.existsSync(file)&&fs.statSync(file).isFile()){
      body=fs.readFileSync(file);type=({'.js':'application/javascript','.css':'text/css','.html':'text/html','.rsc':'text/x-component','.webp':'image/webp','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.mp4':'video/mp4','.json':'application/json'})[path.extname(file)]||'application/octet-stream';
     }else status=404;
    }
   }catch(error){status=500;body=Buffer.from(String(error));errors.push(String(error))}
   await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:status,responseHeaders:[{name:'Content-Type',value:type}],body:body.toString('base64')}).catch(error=>{
     // Navigation can cancel an asset while its disk/API response is in flight.
     if(error?.code!==-32602)errors.push(String(error));
   });
  };
  const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
  const until=async(expression,label)=>{for(let i=0;i<150;i++){if(await run(expression))return;await pause(200)}throw Error('Timed out: '+label)};
  await send('Page.enable');await send('Runtime.enable');await send('Fetch.enable',{patterns:[{urlPattern:'*'}]});

  let init;
  async function load(width,concern='money',lens='pungun',rest=false){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,...(concern==='money'?{choice:'pay',choice3:'keep'}:{}),choice4:rest?'overloaded':'ready',choice5:rest?'pause':'compare'}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('.first-reading-preview-card').length===3",'three preview cards');
  }
  for(const width of [320,390,1366]){
   for(const concern of ['money','work','love','people','dir','health','real_estate']){
    await load(width,concern);
    assert.equal(await run("document.querySelectorAll('.teaser-mask-inline').length"),3);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'preview overflow');
    assert.ok(await run("document.querySelector('.first-reading-preview').innerText.length>750"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-first.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await run("document.querySelector('.teaser-answer-link[href$=\"#free-period\"]').click()");
    await until("!!document.querySelector('[data-free-casebook=complete]')",'free detailed case');
    await until("location.hash==='#free-period' && Math.abs(document.querySelector('#free-period').getBoundingClientRect().top-90)<12",'cross-page anchor');
    assert.equal(await run("document.querySelectorAll('[data-free-chapter]').length"),5);
    assert.ok(await run("document.body.innerText.includes('첫 풀이에서 멈췄던 시기의 답')"));
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'free overflow');
    await run("document.querySelector('.free-reading-index a[href=\"#free-casebook\"]').click()");
    await until("location.hash==='#free-casebook'",'casebook navigation');
    assert.ok(await run("document.querySelector('.free-reading-casebook').innerText.includes('이렇게 말해')"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-free-case.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    if(concern==='money'){
     await run("document.querySelector('.reading-paid-next').scrollIntoView()");
     fs.writeFileSync(path.join(out,`${width}-paid-next.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
     await run("document.querySelector('.reading-paid-next button').click()");
     await until("!!document.querySelector('.checkout-reading-intent')",'paid question carried to checkout');
     assert.ok(await run("document.querySelector('h1.conversion-title').textContent===JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"));
    }
    checks.push({width,concern,concreteTeaser:true,freeResolution:true,casebook:true,directAnchor:true,noOverflow:true});
   }
   await load(width,'money','pungun',true);
   await run("document.querySelector('.first-reading-preview>a.btn').click()");
   await until("document.querySelectorAll('[data-free-chapter]').length===5",'rest reading');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next,.free-reading-casebook').length"),0);
   await load(width,'money','dongja');
   await run("document.querySelector('.first-reading-preview>a.btn').click()");
   await until("document.querySelectorAll('[data-free-chapter]').length===5",'free only reading');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next').length"),0);
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'app-browser-check.json'),JSON.stringify({scope:'compiled app + isolated synthetic API; payments disabled',checks,errors},null,2));
  await send('Fetch.disable');
  await send('Page.navigate',{url:require('node:url').pathToFileURL(path.join(out,'review.html')).href});
  await until("document.querySelectorAll('#pick option').length===7",'review artifact');
  fs.writeFileSync(path.join(out,'review.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  console.log(JSON.stringify({checks,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill();apiServer.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'app-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill();apiServer.kill()});
