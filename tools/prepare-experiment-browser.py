from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=(root/'tools/check-free-depth.cjs').read_text(encoding='utf-8').split('  for(const width of [320,390,1366]){')[0]
s=s.replace('const port=24276,errors=[],checks=[];','const port=24276,errors=[],checks=[],observed=[];let experimentSid="browser-0000000000000001";')
s=s.replace("const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search", "if(u.pathname.endsWith('/v1/events'))observed.push(...JSON.parse(req.postData).events);\n     const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search")
s=s.replace('admin:true','admin:false')
s=s.replace("sessionStorage.setItem('sd.qa','1');", "sessionStorage.removeItem('sd.qa');localStorage.setItem('sajudang-sid',${JSON.stringify(experimentSid)});Object.defineProperty(navigator,'webdriver',{get:()=>false});")
s+='''
  for(const width of [320,390,1366]){
   for(const arm of [0,1]){
    experimentSid=arm===0?'browser-0000000000000001':'browser-0000000000000000';
    await load(width,'money');
    await run("document.querySelector('.first-reading-preview>a.btn').click()");
    await until("!!document.querySelector('[data-free-experiment]')",'experiment mounted');
    await run("document.querySelector('[data-free-experiment]').scrollIntoView()");
    await until(`document.querySelector('[data-free-experiment]').dataset.freeExperiment==='${arm}'`,'correct arm');
    assert.equal(await run("document.querySelectorAll('.specific-reading-closeup').length"),arm);
    if(arm===1)assert.equal(await run("document.querySelector('.specific-reading-closeup h2').innerText"),await run("document.querySelector('.portrait-verdict').innerText"));
    await pause(1400);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    fs.writeFileSync(path.join(out,`${width}-experiment-${arm}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await run("document.querySelector('[data-free-feedback]').scrollIntoView()");
    await pause(150);
    await run("document.querySelector('[data-free-feedback] .reading-feedback-options button').click();document.querySelectorAll('[data-free-feedback] .reading-feedback-options')[1].querySelector('button').click()");
    assert.equal(await run("document.querySelectorAll('[data-free-feedback] button:disabled').length"),7);
    await run("document.querySelector('.reading-paid-next button').click()");
    await until("!!document.querySelector('.checkout-reading-intent')",'same question checkout');
    await pause(4500);
    checks.push({width,arm,sourceMatches:true,feedbackOptional:true,checkoutContinues:true});
   }
  }
  for(const sid of ['browser-0000000000000000','browser-0000000000000001']){
   for(const name of ['free_reading_exposed','free_feedback_view','free_specificity','free_purchase_intent','free_offer_click'])assert.ok(observed.some(e=>e.sid===sid&&e.name===name&&e.n===2),sid+' '+name);
  }
  assert.ok(observed.every(e=>!('chart_id' in e)&&!('birth' in e)&&!('concern' in e)));
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'experiment-browser-check.json'),JSON.stringify({scope:'Both real candidate arms, isolated API only; all payment endpoints disabled',checks,eventNames:[...new Set(observed.map(e=>e.name))],errors},null,2));
  await send('Browser.close');
 }finally{ws?.close();browser.kill();apiServer.kill()}
})().catch(error=>{console.error(error);process.exitCode=1;browser.kill();apiServer.kill()});
'''
(root/'tools/check-conversion-experiment.cjs').write_text(s,encoding='utf-8')
print('Prepared isolated A/B browser and event checks.')
