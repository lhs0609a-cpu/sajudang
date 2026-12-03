// Exercise the real checkout adapter with a fake PG SDK. Never makes a charge.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('../apps/web/node_modules/typescript');
const source = fs.readFileSync('apps/web/lib/toss.ts', 'utf8');
const js = ts.transpileModule(source, {compilerOptions: {module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2020}}).outputText;
const events = [], requests = [];
let failure;
const context = {
  exports:{}, setTimeout, clearTimeout,
  require(name) { assert.equal(name, '@/lib/track'); return {track:(...args)=>events.push(args)}; },
  window: {location:{origin:'https://example.test'}, TossPayments:()=>({payment:()=>({
    requestPayment:async request=>{requests.push(request); if(failure)throw failure;},
    requestBillingAuth:async request=>{requests.push(request); if(failure)throw failure;},
  })})},
};
vm.runInNewContext(js, context);
async function checkSdkRecovery() {
  for (const mode of ['insert', 'network', 'missing-global', 'timeout']) {
    const timers = new Map(), scripts = [];
    let timerId = 0, appendFailure = false;
    const sdkContext = {
      exports: {},
      require: context.require,
      window: {},
      setTimeout(callback) { const id = ++timerId; timers.set(id, callback); return id; },
      clearTimeout(id) { timers.delete(id); },
      document: {
        createElement() { return {remove() { this.removed = true; }}; },
        head: {appendChild(script) {
          scripts.push(script);
          if (appendFailure) throw new Error('script insertion blocked');
        }},
      },
    };
    vm.runInNewContext(js, sdkContext);
    const {loadToss} = sdkContext.exports;
    appendFailure = mode === 'insert';
    const attempt = loadToss();
    assert.equal(loadToss(), attempt, 'concurrent callers share one SDK load');
    const rejected = assert.rejects(attempt);
    const script = scripts.at(-1);
    if (mode === 'network') script.onerror();
    if (mode === 'missing-global') script.onload();
    if (mode === 'timeout') [...timers.values()][0]();
    await rejected;
    assert.equal(timers.size, 0, `${mode}: timer cleared`);
    assert.equal(script.removed, true, `${mode}: failed script removed`);
    assert.equal(script.onload, null);
    assert.equal(script.onerror, null);
    appendFailure = false;
    const retry = loadToss();
    assert.notEqual(retry, attempt, `${mode}: failure does not poison retries`);
    const factory = () => ({});
    sdkContext.window.TossPayments = factory;
    scripts.at(-1).onload();
    assert.equal(await retry, factory);
    assert.equal(await loadToss(), factory);
    assert.equal(timers.size, 0);
  }
}
(async()=>{
  await checkSdkRecovery();
  const {checkoutCancelled,openCheckout,registerCard}=context.exports;
  for(const code of ['USER_CANCEL','PAY_PROCESS_CANCELED']) {
    assert.equal(checkoutCancelled(code),true);
    assert.equal(checkoutCancelled({code}),true);
  }
  for(const value of [null,undefined,'NETWORK_ERROR',{code:'PAY_PROCESS_ABORTED'},new Error('raw PG detail')]) assert.equal(checkoutCancelled(value),false);
  const opts={clientKey:'fake',orderId:'fake order',amount:9900,orderName:'Test',customerKey:'fake-customer'};
  await openCheckout(opts);
  assert.equal(requests[0].amount.value,9900);
  assert.match(requests[0].successUrl,/order=fake%20order$/);
  assert.deepEqual(events.find(e=>e[0]==='checkout_request').slice(0,2),['checkout_request','d1']);
  assert.equal(events.find(e=>e[0]==='checkout_request')[2].n,1);
  assert.equal(events.filter(e=>e[0]==='checkout_stage' && e[2].stage===2 && e[2].n===2).length,1);
  failure={code:'USER_CANCEL'};
  await assert.rejects(()=>openCheckout(opts),e=>checkoutCancelled(e));
  failure={code:'NETWORK_ERROR'};
  await assert.rejects(()=>openCheckout(opts),e=>!checkoutCancelled(e));
  failure=undefined;
  await registerCard({clientKey:'fake',customerKey:'fake-customer'});
  assert.equal(events.at(-1)[2].n,2);
  assert.ok(!JSON.stringify(events).includes('fake-customer'));
  assert.ok(!JSON.stringify(events).includes('9900'));
  const factory=context.window.TossPayments;
  context.window.TossPayments=undefined;
  context.document={createElement:()=>({remove(){}}),head:{appendChild(el){queueMicrotask(()=>el.onerror());}}};
  await assert.rejects(()=>openCheckout(opts));
  assert.equal(events.at(-1)[0],'checkout_stage');
  assert.equal(events.at(-1)[2].stage,2);
  assert.equal(events.at(-1)[2].n,1);
  context.window.TossPayments=factory;
  await openCheckout(opts);
  assert.equal(events.at(-1)[0],'checkout_request');
  console.log('PASS SDK insertion/network/global/timeout recovery, concurrent loading, checkout cancellation, billing, and metadata boundaries; no PG requests');
})().catch(e=>{console.error(e);process.exitCode=1;});
