const {spawn}=require('node:child_process');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const out=path.resolve('artifacts/experience-review'),port=19863;
const child=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--no-first-run',`--remote-debugging-port=${port}`,`--user-data-dir=${path.join(os.tmpdir(),'sjd-report-'+process.pid)}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 let pages;
 for(let i=0;i<80;i++){try{pages=await(await fetch(`http://127.0.0.1:${port}/json`)).json();if(pages.some(p=>p.type==='page'))break;}catch{}await pause(200);}
 const ws=new WebSocket(pages.find(p=>p.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
 let n=0;const pending=new Map();
 ws.onmessage=e=>{const x=JSON.parse(e.data);if(x.id){const p=pending.get(x.id);pending.delete(x.id);x.error?p.reject(x.error):p.resolve(x.result);}};
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++n;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 try{
  await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1366,height:950,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:require('node:url').pathToFileURL(path.join(out,'검토결과.html')).href});await pause(1200);
  const result=await send('Runtime.evaluate',{expression:`({title:document.title,rows:document.querySelectorAll('#risks tbody tr').length,examples:document.querySelectorAll('body > details').length,overflow:document.documentElement.scrollWidth>innerWidth,koreanNames:document.body.innerText.includes('풍운도령')})`,returnByValue:true});
  fs.writeFileSync(path.join(out,'artifact-check.json'),JSON.stringify(result.result.value,null,2));
  assert.equal(result.result.value.rows,35);assert.equal(result.result.value.examples,20);assert.equal(result.result.value.overflow,false);assert.equal(result.result.value.koreanNames,true);
  const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(out,'검토결과.png'),Buffer.from(shot.data,'base64'));
  console.log('Report checked: 35 risks, 20 examples, no overflow');
 }finally{await send('Browser.close').catch(()=>{});ws.close();child.kill();}
})().catch(e=>{console.error(e);child.kill();process.exitCode=1;});
