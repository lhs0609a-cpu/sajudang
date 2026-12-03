// Rewrite authored text tokens, never runtime DOM or user-entered text.
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
console.log('Loading text parser');
const ts=require(process.env.SJD_TYPESCRIPT||require.resolve('typescript',{paths:[path.join(root,'apps/web')]}));
console.log('Collecting UI files');
const rules=JSON.parse(fs.readFileSync(path.join(root,'seed/easy-display-copy.json'),'utf8'));
const phrases=Object.entries(rules.phrases).filter(([a,b])=>a!==b).sort((a,b)=>b[0].length-a[0].length);
const endings=Object.entries(rules.endings).sort((a,b)=>b[0].length-a[0].length);
const blocks=JSON.parse(fs.readFileSync(path.join(root,'seed/easy-display-blocks.json'),'utf8'));
function plain(s){const exact=blocks[s.replace(/\s+/g,' ').trim()];if(exact)s=s.replace(/\S[\s\S]*\S|\S/,exact);for(const[a,b]of phrases)s=s.split(a).join(b);for(const[a,b]of endings)s=s.replace(new RegExp(a+'(?=$|[^가-힣])','g'),b);return s;}
const apply=process.argv.includes('--write'),out=path.join(root,'output/all-pages-easy-20261001');fs.mkdirSync(out,{recursive:true});
const rows=[],files=[];
function walk(dir){for(const e of fs.readdirSync(dir,{withFileTypes:true})){const p=path.join(dir,e.name);if(e.isDirectory())walk(p);else if(/\.(tsx?|json)$/.test(p))files.push(p);}}
for(const dir of ['app','components','lib'])walk(path.join(root,'apps/web',dir));
console.log('Files: '+files.length);
let scanned=0;
for(const file of files){
 if(scanned++%20===0)console.log('Reviewing file '+scanned+'/'+files.length);
 const raw=fs.readFileSync(file,'utf8'),relative=path.relative(root,file).replaceAll('\\','/');
 if(file.endsWith('.json')){
  // Character IDs, proper names and configuration values are not prose.
  if(!file.endsWith('character-profiles.json'))continue;
  const obj=JSON.parse(raw);function visit(o,key=''){if(typeof o==='string'){if(['name','id','voice','you','image','portrait','slug'].includes(key))return o;const next=plain(o);if(/[가-힣]/.test(o))rows.push({file:relative,before:o,after:next,changed:o!==next});return next;}if(Array.isArray(o))return o.map(x=>visit(x,key));if(o&&typeof o==='object')for(const k of Object.keys(o))o[k]=visit(o[k],k);return o;}visit(obj);if(apply)fs.writeFileSync(file,JSON.stringify(obj,null,2)+'\n');continue;
 }
 const source=ts.createSourceFile(file,raw,ts.ScriptTarget.Latest,true,file.endsWith('.tsx')?ts.ScriptKind.TSX:ts.ScriptKind.TS),edits=[];
 function visit(n){
  const fragment=ts.isTemplateHead(n)||ts.isTemplateMiddle(n)||ts.isTemplateTail(n);
  if(ts.isStringLiteral(n)||ts.isNoSubstitutionTemplateLiteral(n)||ts.isJsxText(n)||fragment){
   const value=ts.isJsxText(n)?n.getFullText(source):n.text;
   if(/[가-힣]/.test(value)){
    const next=plain(value);rows.push({file:relative,line:source.getLineAndCharacterOfPosition(n.getStart(source)).line+1,before:value,after:next,changed:value!==next});
    if(value!==next){const jsx=ts.isJsxText(n),attr=ts.isJsxAttribute(n.parent);const template=next.replaceAll('\\','\\\\').replaceAll('`','\\`').replaceAll('${','\\${');edits.push({start:jsx?n.pos:n.getStart(source),end:n.end,text:jsx?next:fragment?(ts.isTemplateHead(n)?'`':'}')+template+(ts.isTemplateTail(n)?'`':'${'):attr?'"'+next.replaceAll('&','&amp;').replaceAll('"','&quot;')+'"':JSON.stringify(next)});}
   }
  }
  ts.forEachChild(n,visit);
 }
 visit(source);if(apply&&edits.length){let s=raw;for(const e of edits.sort((a,b)=>b.start-a.start))s=s.slice(0,e.start)+e.text+s.slice(e.end);fs.writeFileSync(file,s);}
}
fs.writeFileSync(path.join(out,apply?'ui-copy-changes.json':'ui-copy-inventory.json'),JSON.stringify(rows,null,2));
const hard=rows.filter(r=>r.after.trim().length>100&&!r.file.includes('/api/')).sort((a,b)=>b.after.length-a.after.length);
fs.writeFileSync(path.join(out,'long-ui-copy.json'),JSON.stringify(hard,null,2));
console.log(JSON.stringify({files:files.length,texts:rows.length,changed:rows.filter(r=>r.changed).length,apply}));
