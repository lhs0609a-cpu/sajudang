const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const ts=require('../apps/web/node_modules/typescript');const cache={};
function load(name){if(cache[name])return cache[name];const code=ts.transpileModule(fs.readFileSync(path.join('apps/web/lib',name+'.ts'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText;const ctx={exports:{},Date,require:n=>load(n.replace('./',''))};vm.runInNewContext(code,ctx);return cache[name]=ctx.exports;}
const lib=load('free-reading-experiment');
for(const [sid,arm] of [['browser-0000000000000000',1],['browser-0000000000000001',0],['browser-0000000000000010',0],['browser-0000000000000100',0],['abcdefgh12345678',0],['a'.repeat(32),0]])assert.equal(lib.freeReadingVariant(sid),arm);
assert.equal(lib.enrollmentOpen(Date.parse('2026-10-06')),false);assert.equal(lib.enrollmentOpen(Date.parse('2026-10-08')),true);assert.equal(lib.enrollmentOpen(Date.parse('2026-11-04')),false);
assert.equal(lib.enrollmentOpen(Date.parse('2026-10-12T01:55:00Z')),false);
const detail=fs.readFileSync('apps/web/components/FreeReadingDetail.tsx','utf8');
assert.ok(!detail.includes('<FreeReadingExperiment'),'Archived closeup must not duplicate the actual reading');
const html='<h2 class="portrait-verdict">Actual verdict</h2><div class="portrait-lived" data-lived-reading="v1">'+['Motive','Outer','Scene','Cost'].map(x=>`<h3>${x}</h3><p>${x} actual paragraph</p>`).join('')+'</div>';
const reading=lib.specificReading(html);assert.equal(reading.verdict,'Actual verdict');assert.equal(reading.scene.paragraphs[0],'Scene actual paragraph');assert.equal(reading.cost.paragraphs[0],'Cost actual paragraph');
assert.equal(lib.specificReading('<p>Generic text</p>'),null);
assert.equal(lib.specificReading(html.replace('portrait-verdict','missing')),null);
const marked='<h2 class="portrait-verdict">Actual verdict</h2><div class="portrait-lived">'+['cost','say','scene','motive'].map(x=>`<section data-reading-part="${x}"><h3>${x}</h3><p>${x} actual paragraph</p></section>`).join('')+'</div>';
assert.equal(lib.specificReading(marked).scene.paragraphs[0],'scene actual paragraph');
assert.equal(lib.specificReading(marked).cost.paragraphs[0],'cost actual paragraph');
assert.equal(lib.specificReading(marked.replace('data-reading-part="motive"','data-reading-part="missing"')),null);
console.log('PASS stable assignment, enrollment window and actual-source-only closeup.');
