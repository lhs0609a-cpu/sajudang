// Execute the real modules with controlled storage, clock and transport failures.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ts=require('../apps/web/node_modules/typescript');
function load(file,globals,imports){const exports={};vm.runInNewContext(ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText,{exports,require:n=>{assert(n in imports,n);return imports[n]},...globals});return exports;}
function storage(){const m=new Map();return {getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)}}
(async()=>{
 let now=1000,cleanup,listener,beaconMode=false,requests=[];
 const localStorage=storage(),sessionStorage=storage(),document={hidden:false,addEventListener:(name,f)=>{if(name==='visibilitychange')listener=f},removeEventListener(){}};
 const track=load('apps/web/lib/track.ts',{localStorage,sessionStorage,window:{location:{search:'',pathname:'/'},addEventListener(){}},document,navigator:{sendBeacon(){if(beaconMode==='throw')throw Error('blocked');return beaconMode}},crypto:{randomUUID:()=> 'a'.repeat(32)},URLSearchParams,Blob,process:{env:{}},innerWidth:390,setTimeout:()=>1,clearTimeout(){},Date:{now:()=>now},fetch:(url,o)=>{requests.push(JSON.parse(o.body));return Promise.resolve({ok:true})}},{react:{useRef:v=>({current:v}),useEffect:f=>{cleanup=f()}},'@/lib/api':{API_BASE:'http://test.invalid'}});
 for(const mode of [false,'throw']){beaconMode=mode;const before=requests.length;track.track('screen','a5');track.flush(true);assert.equal(requests.length,before+1,'beacon failure falls back');}
 beaconMode=true;const before=requests.length;track.track('screen','a5');track.flush(true);assert.equal(requests.length,before,'accepted beacon is not duplicated');
 track.useScreen('a5');now+=500;document.hidden=true;listener();now+=10000;document.hidden=false;listener();now+=500;cleanup();track.flush();
 const events=requests.at(-1).events;assert.equal(events.find(e=>e.name==='screen_leave').ms,1000);assert(!events.some(e=>e.name==='drop_guess'));assert(events.some(e=>e.name==='reading_entry'));
 track.readingOpen('a7');track.readingOpen('d0');track.flush();assert(requests.at(-1).events.every(e=>e.yes===0),'same visit remains first-time');
 now+=1800001;track.readingOpen('a7');track.flush();assert.equal(requests.at(-1).events[0].yes,1,'new visit after inactivity is returning');
 let state,resets=0,lastOptions,timer,deny=false;
 const memberStorage=storage(),originalGet=memberStorage.getItem;memberStorage.getItem=k=>{if(deny)throw Error('denied');return originalGet(k)};
 memberStorage.setItem=(k,v)=>{if(deny)throw Error('denied')};memberStorage.removeItem=()=>{if(deny)throw Error('denied')};
 const member=load('apps/web/lib/member.ts',{localStorage:memberStorage,sessionStorage,Map,AbortController,setTimeout:f=>{timer=f;return 1},clearTimeout(){},fetch:(u,o)=>{lastOptions=o;return new Promise((resolve,reject)=>o.signal.addEventListener('abort',()=>reject(Error('aborted'))))}},{zustand:{create:f=>{state=f();const store=()=>state;store.getState=()=>state;store.setState=p=>Object.assign(state,p);return store}},'./store':{useSession:{getState:()=>({reset(){resets++},set(){}})}},'./topic-answers':{},'./reading-intent':{clearReadingIntent(){}}});
 deny=true;member.acceptMember({id:'user-a',session_id:'a'});assert.equal(state.user.id,'user-a');assert.equal(resets,1,'unknown persisted identity is not merged');
 member.acceptMember({id:'user-b',session_id:'b'});assert.equal(state.user.id,'user-b');assert.equal(resets,2,'account switch resets old reading');member.clearMember();assert.equal(state.user,null);
 const pending=member.memberCall('/me');assert(lastOptions.signal);timer();await assert.rejects(pending);assert(lastOptions.signal.aborted);
 console.log('PASS: beacon fallback/no double-send; active time; first-visit consistency; blocked-storage login/logout/account isolation; request timeout.');
})().catch(e=>{console.error(e);process.exitCode=1});
