  const cases=[];
  const record=async(name,extra={})=>{
    const data=await run(`(()=>{const visible=e=>e.getClientRects().length&&!e.closest('details:not([open])');return {url:location.pathname+location.search,width:innerWidth,height:innerHeight,scrollY,pageHeight:document.documentElement.scrollHeight,overflow:document.documentElement.scrollWidth>innerWidth+1,heading:document.querySelector('h1')?.innerText,alerts:[...document.querySelectorAll('[role=alert]')].map(e=>e.innerText),buttons:[...document.querySelectorAll('button,a.btn')].filter(visible).map(e=>({text:e.innerText,disabled:e.disabled??false,y:Math.round(e.getBoundingClientRect().top+scrollY),h:Math.round(e.getBoundingClientRect().height)})),brokenAnchors:[...document.querySelectorAll('a[href^="#"]')].filter(visible).map(e=>e.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(h.slice(1)))}})()`);
    cases.push({name,...extra,...data});fs.writeFileSync(path.join(out,'cases.json'),JSON.stringify({cases,errors},null,2));return data;
  };
  const click=async text=>run(`(()=>{const e=[...document.querySelectorAll('button,a.btn')].find(e=>e.innerText.includes(${JSON.stringify(text)}));if(!e)throw Error('missing button');e.click()})()`);
  const nav=async url=>{await send('Page.navigate',{url:origin+url});await until('document.readyState==="complete"','document');await pause(900)};
  await send('Page.addScriptToEvaluateOnNewDocument',{source:"sessionStorage.setItem('sd.qa','1');localStorage.setItem('sd.sound','off');"});
  for(const width of [320,390,768,1366]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:800,deviceScaleFactor:1,mobile:width<600});
    await nav('/?qa=1');await run("localStorage.removeItem('sajudang-session')");
    await nav('/?qa=1');await until("!!document.querySelector('.entry-welcome')",'entry');
    await record('landing');
    await click('무료로 읽기');await until("!!document.querySelector('.entry-concern-grid')",'concerns');await record('concerns');
    await run("document.querySelector('.entry-concern-grid button').click()");await until("!!document.querySelector('.entry-situation')",'situation');await record('situation');
    await run("document.querySelector('.entry-situation [role=group] button').click()");
    await record('situation-selected');
    await send('Page.reload');await until("!!document.querySelector('.entry-situation')",'reload situation');
    await record('situation-reload',{selectedAfterReload:await run("document.querySelectorAll('.entry-situation [aria-pressed=true]').length")});
    await click('추가 답변 없이');await until("!!document.querySelector('#birth-year')",'birth');await record('birth');
    await run(`(()=>{for(const [key,val] of [['year','1993'],['month','11'],['day','25']]){const e=document.getElementById('birth-'+key);Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set.call(e,val);e.dispatchEvent(new Event('change',{bubbles:true}));}})()`);
    await pause(400);
    // React rerenders dependent selects, so repeat the day after year/month settle.
    await run("const d=document.getElementById('birth-day');Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set.call(d,'25');d.dispatchEvent(new Event('change',{bubbles:true}));");
    await click('여성');await click('태어난 시간으로');await until("!!document.querySelector('#birth-hour')",'hour');await record('hour');
    await click('시간을 모르겠습니다');await until("!!document.querySelector('.entry-axis-grid')",'axis');await record('axis');
    await click('잘 모르겠습니다');await until("!!document.querySelector('.entry-chart')",'chart');await record('chart');
    await click('내 고민의 무료 해석');await until("document.querySelectorAll('[data-complete-first-reading]').length===3",'first');await record('first');
    const exposure=await run("[...document.querySelectorAll('[data-reading-exposure]')].map(e=>({stage:e.dataset.readingExposure,height:e.getBoundingClientRect().height,halfCanFit:e.getBoundingClientRect().height/2<=innerHeight}))");
    await record('exposure-geometry',{exposure});await shot(width+'-first.png');
    await click('내 상황에 맞는 풀이');await until("!!document.querySelector('.reading-paid-next')",'free');await record('free');
    await shot(width+'-free.png');
  }
  // Browser Back follows history, independent of the in-page Back button.
  await nav('/me');await nav('/?step=a1');await click('무료로 읽기');await until("!!document.querySelector('.entry-concern-grid')",'back test');
  const before=await run('location.pathname+location.search');await run('history.back()');await pause(1400);await record('browser-back',{before});
  // Every topic specification can be loaded without submitting a birth date.
  const topics=await run(`Promise.all(['money','work','love','people','dir','health','real_estate'].map(async topic=>{const r=await fetch('/api/backend/v1/report/topic/'+topic+'?lens_id=pungun');const body=await r.json();return {topic,status:r.status,questions:[body.q,body.q2,body.q3,body.q4,body.q5].filter(Boolean).length}}))`);
  fs.writeFileSync(path.join(out,'topics.json'),JSON.stringify(topics,null,2));
  await nav('/?step=a7');await until("document.querySelectorAll('[data-complete-first-reading]').length===3",'storage baseline');
  const saved=await run("localStorage.getItem('sajudang-session')");
  // Full storage denial: isolate in this document, not the rest of the browser.
  const denied=await send('Page.addScriptToEvaluateOnNewDocument',{source:"Storage.prototype.setItem=function(){throw new DOMException('QA blocked','QuotaExceededError')};"});
  await nav('/?step=a5');await record('storage-denied-before');await run("document.querySelector('.entry-concern-grid button')?.click()");await pause(1200);await record('storage-denied-after');
  await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:denied.identifier});
  await nav('/?step=a7');
  // Initial report 503 and a 20-second timeout are separate recovery paths.
  const delay=await send('Page.addScriptToEvaluateOnNewDocument',{source:"const originalFetch=window.fetch;window.fetch=(url,init)=>String(url).includes('/v1/report')?new Promise((resolve,reject)=>{init?.signal?.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError')))}):originalFetch(url,init);"});
  await nav('/pay?step=d0');await until("document.body.innerText.includes('연결이 오래 걸리고')",'20 second read timeout');await record('report-timeout');
  await send('Page.removeScriptToEvaluateOnNewDocument',{identifier:delay.identifier});
  await nav('/pay?step=d0');await until("!!document.querySelector('.reading-paid-next')",'timeout recovery');await record('timeout-recovered');
  fs.writeFileSync(path.join(out,'cases.json'),JSON.stringify({cases,errors,topics,actualPaymentExecuted:false,productionEventsChecked:false},null,2));
  console.log(JSON.stringify({cases:cases.length,errors:errors.length,topics:topics.length}));
