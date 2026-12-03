const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('../apps/web/node_modules/typescript');

const source = fs.readFileSync('apps/web/lib/reading-journey.ts', 'utf8');
const compiled = ts.transpileModule(source, {compilerOptions: {
  target:ts.ScriptTarget.ES2020, module:ts.ModuleKind.CommonJS,
}}).outputText;
const context = {exports:{}};
vm.runInNewContext(compiled,context);
const {freeRevelation} = context.exports;
const legacy = {id:'spine',html:'<p class="bite"><mark>예전 공통 결론</mark></p>',source:'예전 근거'};
const paid = {id:'why',html:'<p>유료 공통 원인</p>',source:'공통 근거'};
const specialist = (verdict,proof) => ({id:'spine_depth',html:'<p>계산 원문</p>',source:'옛 근거',
  reader_html:`<div><h3>관점</h3><p>${verdict}</p><h3>사주 근거</h3><p>${proof}</p><details><p>접힌 원문은 첫 결론이 아님</p></details></div>`});
assert.equal(freeRevelation([legacy,paid,specialist('행수의 판단','실력 글자 3개')]).title,'행수의 판단');
assert.equal(freeRevelation([legacy,specialist('훈장의 판단','배움 글자 1개')]).source,'배움 글자 1개');
assert.notEqual(freeRevelation([specialist('배움 우선','근거 A')]).title,
                freeRevelation([specialist('실행 우선','근거 B')]).title);
assert.equal(freeRevelation([legacy]).title,'예전 공통 결론');
assert.equal(freeRevelation([{...specialist('옛 제목','옛 근거'),reader_summary:'서버가 정한 요약',reader_evidence:'서버가 정한 근거'}]).title,'서버가 정한 요약');
assert.equal(freeRevelation([{...specialist('옛 제목','옛 근거'),reader_summary:'서버가 정한 요약',reader_evidence:'서버가 정한 근거'}]).source,'서버가 정한 근거');
assert.equal(freeRevelation([]),null);
assert.equal(freeRevelation([{id:'spine_depth',reader_html:'<details><p>비공개 계산</p></details>'}]),null);
console.log('PASS: first-screen specialist verdict, chart sensitivity, evidence, legacy fallback, hidden content');
