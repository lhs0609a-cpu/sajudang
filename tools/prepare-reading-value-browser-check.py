"""Reuse the local compiled-page harness with this change's actual journey."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=(root/'tools/check-free-value-app.cjs').read_text(encoding='utf-8')
head=source[:source.index('  let init;')]
head=head.replace('.next-free-consultation','.next-reading-value').replace('output/free-value-20261005','output/reading-value-20261006').replace('8048','8056').replace('const port=24254','const port=24276')
tail=r'''
  let init;
  async function load(width,concern='money',lens='pungun',rest=false){
   if(init)await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:init});
   const state={...birth,chartId:chart.chart_id,features:chart.features,sessionId:crypto.randomUUID(),cur:lens,concern,concernSet:true,sexSet:true,hourKnown:false,city:'서울',tier:'free',admin:false,adminSet:true,read:[],skipped:[],relayUsed:0,
    topicPick:{chartId:chart.chart_id,lensId:lens,concern,...(concern==='money'?{choice:'pay',choice3:'keep'}:{}),choice4:rest?'overloaded':'ready',choice5:rest?'pause':'compare'}};
   init=(await send('Page.addScriptToEvaluateOnNewDocument',{source:`localStorage.setItem('sajudang-session',${JSON.stringify(JSON.stringify({state,version:0}))});localStorage.setItem('sd.sound','off');sessionStorage.setItem('sd.qa','1');`})).identifier;
   await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/?step=a7'});
   await until("document.querySelectorAll('.first-reading-preview-card').length===3",'three preview cards');
  }
  for(const width of [320,390,1366]){
   for(const concern of ['money','work','love','people','dir','health','real_estate']){
    await load(width,concern);
    assert.equal(await run("document.querySelectorAll('.teaser-mask-inline').length"),3);
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'preview overflow');
    assert.ok(await run("document.querySelector('.first-reading-preview').innerText.length>750"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-first.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await run("document.querySelector('.teaser-answer-link[href$=\"#free-period\"]').click()");
    await until("!!document.querySelector('[data-free-casebook=complete]')",'free detailed case');
    await until("location.hash==='#free-period' && document.querySelector('#free-period').getBoundingClientRect().top>=0 && document.querySelector('#free-period').getBoundingClientRect().top<250",'cross-page anchor');
    assert.equal(await run("document.querySelectorAll('[data-free-chapter]').length"),5);
    assert.ok(await run("document.body.innerText.includes('첫 풀이에서 멈췄던 시기의 답')"));
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'),'free overflow');
    await run("document.querySelector('.free-reading-index a[href=\"#free-casebook\"]').click()");
    await until("location.hash==='#free-casebook'",'casebook navigation');
    assert.ok(await run("document.querySelector('.free-reading-casebook').innerText.includes('이렇게 말해')"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-free-case.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    if(concern==='money'){
     await run("document.querySelector('.reading-paid-next').scrollIntoView()");
     fs.writeFileSync(path.join(out,`${width}-paid-next.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
     await run("document.querySelector('.reading-paid-next button').click()");
     await until("!!document.querySelector('.checkout-reading-intent')",'paid question carried to checkout');
     assert.ok(await run("document.querySelector('h1.conversion-title').textContent===JSON.parse(sessionStorage.getItem('sd.reading-intent')).question"));
    }
    checks.push({width,concern,concreteTeaser:true,freeResolution:true,casebook:true,directAnchor:true,noOverflow:true});
   }
   await load(width,'money','pungun',true);
   await run("document.querySelector('.first-reading-preview>a.btn').click()");
   await until("document.querySelectorAll('[data-free-chapter]').length===5",'rest reading');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next,.free-reading-casebook').length"),0);
   await load(width,'money','dongja');
   await run("document.querySelector('.first-reading-preview>a.btn').click()");
   await until("document.querySelectorAll('[data-free-chapter]').length===5",'free only reading');
   assert.equal(await run("document.querySelectorAll('.reading-paid-next').length"),0);
  }
  assert.equal(errors.length,0,JSON.stringify(errors));
  fs.writeFileSync(path.join(out,'app-browser-check.json'),JSON.stringify({scope:'compiled app + isolated synthetic API; payments disabled',checks,errors},null,2));
  await send('Fetch.disable');
  await send('Page.navigate',{url:require('node:url').pathToFileURL(path.join(out,'review.html')).href});
  await until("document.querySelectorAll('#pick option').length===7",'review artifact');
  fs.writeFileSync(path.join(out,'review.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  console.log(JSON.stringify({checks,errors}));await send('Browser.close');
 }finally{ws?.close();browser.kill();apiServer.kill()}
})().catch(error=>{console.error(error);fs.writeFileSync(path.join(out,'app-browser-failure.json'),JSON.stringify({error:String(error),errors,checks},null,2));process.exitCode=1;browser.kill();apiServer.kill()});
'''
(root/'tools/check-reading-value-app.cjs').write_text(head+tail,encoding='utf-8')
print('Prepared compiled app journey checks.')
