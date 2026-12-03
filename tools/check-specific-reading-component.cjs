// Offline browser component test. No application server or payment is started.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const ts=require('../apps/web/node_modules/typescript');
const out=path.resolve('output/specific-reading-20261016');
const fixture=JSON.parse(fs.readFileSync(path.join(out,'component-fixture.json'),'utf8'));
const sources={
 '@/lib/current-problem':'apps/web/lib/current-problem.ts',
 './ReadingExposure':'apps/web/components/ReadingExposure.tsx',
 './ReadingRetentionFeedback':'apps/web/components/ReadingRetentionFeedback.tsx',
 'CurrentProblemReading':'apps/web/components/CurrentProblemReading.tsx',
};
const modules=Object.entries(sources).map(([name,file])=>`${JSON.stringify(name)}:function(module,exports,require){${ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020,jsx:ts.JsxEmit.ReactJSX}}).outputText}}`).join(',');
const react=fs.readFileSync('apps/web/node_modules/react/umd/react.development.js','utf8');
const dom=fs.readFileSync('apps/web/node_modules/react-dom/umd/react-dom.development.js','utf8');
const script=`${react}\n${dom}\nwindow.events=[];const modules={${modules}},cache={};function require(n){if(n==='react')return React;if(n==='react/jsx-runtime')return {jsx:(t,p,k)=>React.createElement(t,{...p,key:k}),jsxs:(t,p,k)=>React.createElement(t,{...p,key:k}),Fragment:React.Fragment};if(n==='@/lib/reading-retention')return {readingEvent:(...a)=>events.push(a)};if(cache[n])return cache[n].exports;const m={exports:{}};cache[n]=m;modules[n](m,m.exports,require);return m.exports;}
const spec=${JSON.stringify(fixture)};window.spec=spec;function App(){const [value,setValue]=React.useState();window.value=value;return React.createElement(require('CurrentProblemReading').default,{spec,value,onChange:setValue});}ReactDOM.createRoot(document.getElementById('root')).render(React.createElement(App));`;
fs.writeFileSync(path.join(out,'component.html'),`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Offline component check</title><style>body{font:17px/1.7 system-ui;max-width:720px;margin:20px auto;padding:0 16px}button{font:inherit;padding:10px;margin:4px;max-width:100%;white-space:normal}details{margin:16px 0}p{overflow-wrap:anywhere}</style><div id="root"></div><script>${script.replace(/<\/script/gi,'<\\/script')}</script>`);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'sjd-specific-component-'));
const browser=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless=new','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${profile}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{let ws;try{
 const portFile=path.join(profile,'DevToolsActivePort');for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
 const port=fs.readFileSync(portFile,'utf8').split('\n')[0];const tabs=await(await fetch(`http://127.0.0.1:${port}/json`)).json();
 ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
 let seq=0;const pending=new Map(),errors=[];ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result);}if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails)};
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq,timer=setTimeout(()=>reject(Error(method+' timeout')),15000);pending.set(id,{resolve:x=>{clearTimeout(timer);resolve(x)},reject});ws.send(JSON.stringify({id,method,params}));});
 const run=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});assert.ok(!r.exceptionDetails,JSON.stringify(r.exceptionDetails));return r.result.value};
 await send('Page.enable');await send('Runtime.enable');await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await send('Page.navigate',{url:require('node:url').pathToFileURL(path.join(out,'component.html')).href});
 for(let i=0;i<100;i++){if(await run('!!document.querySelector("[data-current-problem-form]")'))break;await pause(100);}
 const click=async (group,index)=>{await run(`document.querySelectorAll('[aria-label="${group}"] button')[${index}].click()`);await pause(100);};
 await click('현재 막힌 상황',0);await click('현재 상황의 이유',0);
 assert.equal(await run('value.reason'),'a');
 assert.ok(await run('document.getElementById("root").textContent.includes(spec.options[0].reasons[0].depth.scene)'));
 await click('현실 조건',0);assert.equal(await run('value.constraint'),'resource');
 assert.ok(await run('document.getElementById("root").textContent.includes(spec.constraints[0].action)'));
 await click('현재 상황의 이유',1);assert.equal(await run('value.reason'),'b');assert.equal(await run('value.constraint===undefined'),true);
 assert.equal(await run('document.getElementById("root").textContent.includes(spec.options[0].reasons[0].depth.scene)'),false);
 await run(`Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='이 사주 관점은 나와 달라요').click()`);await pause(100);
 assert.equal(await run('value.resonance'),'different');assert.equal(await run('document.getElementById("root").textContent.includes(spec.options[0].reasons[1].depth.perspective)'),false);
 await run(`Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='내 경험과 달라요').click()`);await pause(100);assert.equal(await run('value.reason'),'unknown');
 assert.equal(await run('document.querySelector("[data-current-problem-result]").dataset.currentProblemResult'),'unconfirmed');
 await click('현재 상황의 이유',0);
 for(const width of [320,390,1366]){await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});await pause(100);assert.equal(await run('document.documentElement.scrollWidth<=innerWidth'),true);fs.writeFileSync(path.join(out,`component-${width}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));}
 assert.deepEqual(errors,[]);
 const result={passed:true,scope:'offline CurrentProblemReading component; real generated spec; fixture CSS; not full-site E2E',checks:['reason-specific scene','constraint action','reason change clears constraint','rejected natal perspective removed','mismatch clears reason','no horizontal overflow at 320/390/1366'],runtime_errors:errors};
 fs.writeFileSync(path.join(out,'component-check.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}finally{if(ws)ws.close();browser.kill();}})().catch(e=>{console.error(e);process.exitCode=1});
