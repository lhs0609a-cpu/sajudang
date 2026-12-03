// Render the real component to verify rejected interpretations stay rejected.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ts=require('../apps/web/node_modules/typescript');
const {createRequire}=require('node:module'),path=require('node:path');
const appRequire=createRequire(path.resolve('apps/web/package.json'));
const React=appRequire('react'),{renderToStaticMarkup}=appRequire('react-dom/server');
function load(file,deps={}){
 const module={exports:{}};
 const code=ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{
  module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX,esModuleInterop:true
 }}).outputText;
 vm.runInNewContext(code,{module,exports:module.exports,require:name=>name in deps?deps[name]:appRequire(name)});
 return module.exports;
}
const problem=load('apps/web/lib/current-problem.ts');
const View=load('apps/web/components/CurrentProblemReading.tsx',{
 '@/lib/current-problem':problem,
 '@/lib/reading-retention':{readingEvent(){}},
 './ReadingExposure':({children})=>React.createElement(React.Fragment,null,children),
 './ReadingRetentionFeedback':()=>null,
}).default;
const reason={id:'b',label:'selected-reason',insight:'confirmed-insight',base_action:'BASE_ACTION',action:'PERSONAL_ACTION',
 depth:{scene:'observed-scene',perspective:'NATAL_PERSPECTIVE',comparison:'NATAL_COMPARISON',check:'NATAL_CHECK',basis:'calculated-basis',boundary:'scope'}};
const spec={version:'problem-v1',topic:'saving',question:'choose',options:[{id:'support',label:'support',question:'why',reasons:[reason]}]};
const value={version:'problem-v1',topic:'saving',situation:'support',reason:'b'};
const render=(extra={})=>renderToStaticMarkup(React.createElement(View,{spec,value,onChange(){},...extra}));
const accepted=render();
for(const marker of ['NATAL_PERSPECTIVE','NATAL_COMPARISON','NATAL_CHECK','PERSONAL_ACTION'])assert.ok(accepted.includes(marker));
for(const html of [render({excludePerspective:true}),render({value:{...value,detail_reason:'b',resonance:'different'}}),render({value:undefined,excludePerspective:true})]){
 for(const marker of ['NATAL_PERSPECTIVE','NATAL_COMPARISON','NATAL_CHECK','PERSONAL_ACTION'])assert.ok(!html.includes(marker),marker+' must remain excluded');
 assert.ok(html.includes('BASE_ACTION'));
 assert.ok(html.includes('confirmed-insight'));
}
console.log('Current problem view: accepted, rejected, and unanswered comparison paths passed.');
