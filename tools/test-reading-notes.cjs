// Verify question continuity, entitlement boundaries and durable note behaviour.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const ts=require('../apps/web/node_modules/typescript');
const cache={};const session=new Map();
function load(name){
  if(cache[name])return cache[name];
  const code=ts.transpileModule(fs.readFileSync(path.join('apps/web/lib',name+'.ts'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText;
  const context={exports:{},Date,sessionStorage:{getItem:k=>session.get(k)??null,setItem:(k,v)=>session.set(k,v)},require:n=>load(n.replace('./',''))};
  vm.runInNewContext(code,context);return cache[name]=context.exports;
}
const notes=load('reading-notes'),journey=load('reading-journey'),intent=load('reading-intent');
const report={chart_id:'chart-a',lens:{id:'pungun'},concern:'money',cuts:[
 {id:'spine_depth',title:'Core',source:'<b>calculated evidence</b>',html:'<p class="portrait-overline">Label</p><h2 class="portrait-verdict">Actual judgement</h2><p class="portrait-lead">Actual explanation</p><details><p>Hidden evidence</p></details>'},
 {id:'daeun_now',title:'Current period',source:'Period evidence',html:'<h3>Paid question</h3><p>Actual answer</p><p>Answer conditions</p>'}],practice:{action:'Actual action',review:'Counter evidence'},locked:[{id:'locked',reader_question:'Never unlock locally'}]};
const free=notes.noteFromReport(report);
assert.equal(free.answer,'Actual judgement\nActual explanation');assert.equal(free.action,'Actual action');assert.equal(free.basis,'calculated evidence');
assert.equal(journey.freeRevelation(report.cuts).title,'Actual judgement');
assert.equal(notes.noteFromReport(report,'locked'),null);assert.equal(notes.noteFromReport(report,'missing'),null);
assert.equal(notes.noteFromReport({...report,free_journey:{resting:true}}),null);
assert.equal(notes.noteFromReport({...report,practice:{suggestion_available:false}}),null);
const paid=notes.noteFromReport(report,'daeun_now','The question I purchased');
assert.equal(paid.question,'The question I purchased');assert.equal(paid.answer,'Actual answer\nAnswer conditions');assert.equal(paid.action,'');
const values=new Map(),storage={getItem:k=>values.get(k)??null,setItem:(k,v)=>values.set(k,v)};
notes.saveNote(storage,{...paid,facts:'My facts',next:'One step',review:'When conditions change'});
assert.equal(notes.readNotes(storage)[0].facts,'My facts');assert.match(notes.noteText(notes.readNotes(storage)[0]),/When conditions change/);
notes.saveNote(storage,{...paid,facts:'Updated'});assert.equal(notes.readNotes(storage).length,1);
const other=notes.noteFromReport({...report,chart_id:'chart-b'},'daeun_now','Another birth');
notes.saveNote(storage,other);assert.equal(notes.readNotes(storage).length,2);
notes.removeNote(storage,paid.id);assert.equal(notes.readNotes(storage).length,1);assert.equal(notes.readNotes(storage)[0].chartId,'chart-b');
for(let i=0;i<25;i++)notes.saveNote(storage,notes.noteFromReport({...report,chart_id:'chart-'+i}));assert.equal(notes.readNotes(storage).length,20);
values.set(notes.NOTES_KEY,'invalid');assert.equal(notes.readNotes(storage).length,0);
values.set(notes.NOTES_KEY,JSON.stringify([{...paid,id:'tampered'}]));assert.equal(notes.readNotes(storage).length,0);
assert.throws(()=>notes.saveNote({getItem:()=>null,setItem:()=>{throw Error('quota')}},paid),/quota/);
intent.saveReadingIntent({chartId:'chart-a',lensId:'pungun',concern:'money',question:'Original question',title:'Original chapter',tier:'One',chapterId:'daeun_now'});
assert.equal(intent.loadReadingIntent('chart-a','pungun','money').question,'Original question');
assert.equal(intent.loadReadingIntent('chart-b','pungun','money'),null);assert.equal(intent.loadReadingIntent('chart-a','wolha','money'),null);
assert.equal(intent.loadReadingIntent('chart-a','pungun','love'),null);
const raw=JSON.parse(session.get('sd.reading-intent'));delete raw.at;session.set('sd.reading-intent',JSON.stringify(raw));assert.equal(intent.loadReadingIntent('chart-a','pungun','money'),null);
session.set('sd.reading-intent',JSON.stringify({...raw,at:Date.now()-25*60*60*1000}));assert.equal(intent.loadReadingIntent('chart-a','pungun','money'),null);
console.log('PASS reading notes, accessible chapter boundaries, storage and question continuity.');
