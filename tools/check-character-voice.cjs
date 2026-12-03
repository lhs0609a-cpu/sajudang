const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),web=path.join(root,'apps/web');
const ts=require(path.join(web,'node_modules/typescript'));
const filename=path.join(web,'lib/character-voice.ts');
const output=ts.transpileModule(fs.readFileSync(filename,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020,esModuleInterop:true}}).outputText;
const mod={exports:{}};
vm.runInNewContext(output,{exports:mod.exports,module:mod,require:p=>require(path.resolve(path.dirname(filename),p))});
const {characterText}=mod.exports;
const rows=JSON.parse(fs.readFileSync(path.join(root,'character-parity.json'),'utf8'));
for(const row of rows){
 assert.equal(characterText(row.input,row.lens,row.name,row.sex),row.expected,row.lens+' '+row.input);
 const quote='“오늘은 쉬고 싶어요” · <q>그대가 좋아요</q> · <code>신강</code>';
 assert.equal(characterText(quote,row.lens),quote);
 assert.equal(characterText('<p data-voice="haeyo">확인해 보세요.</p>',row.lens).match(/data-voice="[^"]+"/)[0],'data-voice="haeyo"');
}
console.log(JSON.stringify({characters:20,parityCases:rows.length,quotedInputPreserved:true,htmlAttributesPreserved:true}));
