from pathlib import Path
import os,sys,json
from datetime import date
root=Path(__file__).resolve().parents[1]
release=Path(os.environ['LOCALAPPDATA'])/'sajudang-value-journey-20261007-r1'
out=release.parent/'sajudang-value-journey-review-20261007'
sys.path.insert(0,str(release/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,7))
fixture=build_report(f,'local-paid-fixture','pungun','one','money',extras={'topic':{'choice':'pay','choice3':'keep','choice4':'ready','choice5':'compare'}})
if hasattr(fixture,'model_dump'):fixture=fixture.model_dump(mode='json')
(out/'paid-fixture.json').write_text(json.dumps(fixture,ensure_ascii=False,default=str),encoding='utf-8')
s=(root/'tools/check-personal-reading.cjs').read_text(encoding='utf-8')
s=s.replace("path.join(process.env.LOCALAPPDATA,'sajudang-personal-reading-20261006-r2')","process.cwd()")
s=s.replace('let ws,failRelay=false;','let ws,failRelay=false,paidFixture=false;')
s=s.replace("const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search", """if(paidFixture && u.pathname==='/api/backend/v1/report') {
      const fixture=JSON.parse(fs.readFileSync(path.join(out,'paid-fixture.json'),'utf8'));fixture.chart_id=chart.chart_id;
      await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify(fixture)).toString('base64')});return;
     }
     const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search""")
s=s.replace("await run(\"document.querySelector('.reading-paid-next').scrollIntoView()\");", """assert.ok(await run("!!document.querySelector('[data-reading-notebook] .note-answer')"));
     assert.ok(await run("!document.querySelector('.reading-other-paths').open"));
     assert.ok(await run("!!(document.querySelector('.reading-paid-next').compareDocumentPosition(document.querySelector('.reading-other-paths')) & Node.DOCUMENT_POSITION_FOLLOWING)"));
     await run("document.querySelector('.reading-paid-next').scrollIntoView()");""")
s=s.replace("checks.push({width,concern", """if(concern==='money'){
     await until("!!document.querySelector('[data-selected-question-preview]')",'selected preview ready');
     assert.ok(await run("document.querySelector('[data-selected-question-preview]').innerText.includes(JSON.parse(sessionStorage.getItem('sd.reading-intent')).excerpt)"));
    }
    checks.push({width,concern""")
insert=r'''
  await load(390,'money');
  await run("document.querySelector('.first-reading-preview>a.btn').click()");
  await until("!!document.querySelector('[data-reading-notebook]')",'notebook ready');
  await run("document.querySelector('.note-editor').open=true;document.querySelector('[data-reading-notebook]').scrollIntoView()");
  await run(`document.querySelectorAll('.note-editor textarea').forEach((el,i)=>{Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(el,['확인한 계약 조건','약속을 문서로 확인하기','일주일 뒤 다시 비교하기'][i]);el.dispatchEvent(new Event('input',{bubbles:true}));});`);
  await pause(150);
  await run("document.querySelector('.note-editor button').click()");
  await until("JSON.parse(localStorage.getItem('sd.reading-notes.v1')||'[]').length===1",'saved note');
  assert.ok(await run("JSON.parse(localStorage.getItem('sd.reading-notes.v1'))[0].facts==='확인한 계약 조건'"));
  const coreAnswer=await run("document.querySelector('[data-reading-notebook] .note-answer').innerText");
  assert.ok(await run("document.querySelector('[data-reading-notebook] .note-answer').innerText.includes(document.querySelector('.portrait-verdict').innerText)"));
  fs.writeFileSync(path.join(out,'390-value-note.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await send('Page.navigate',{url:origin+'/me'});
  await until("!!document.querySelector('[data-saved-reading-notes] details')",'persisted note');
  await run("document.querySelector('[data-saved-reading-notes] details').open=true;document.querySelector('[data-saved-reading-notes]').scrollIntoView()");
  assert.equal(await run("document.querySelector('[data-saved-reading-notes] .note-answer').innerText"),coreAnswer);
  assert.ok(await run("document.querySelector('[data-saved-reading-notes]').innerText.includes('약속을 문서로 확인하기')"));
  fs.writeFileSync(path.join(out,'390-saved-note.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await load(390,'money');
  await run("document.querySelector('.first-reading-preview>a.btn').click()");
  await until("!!document.querySelector('.reading-paid-next')",'paid question');
  await run("document.querySelector('.reading-paid-next button').click()");
  await until("!!document.querySelector('[data-selected-question-preview]')",'actual excerpt');
  const selected=await run("JSON.parse(sessionStorage.getItem('sd.reading-intent'))");
  fs.writeFileSync(path.join(out,'390-selected-checkout.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await send('Page.navigate',{url:origin+'/report/pungun?tab=c2&chapter='+selected.chapterId});
  await until("!!document.querySelector('.reading-navigator')",'locked report ready');
  await pause(300);
  assert.equal(await run("document.querySelectorAll('[data-reading-notebook]').length"),0,'locked chapter cannot become a note');
  paidFixture=true;
  await send('Page.navigate',{url:origin+'/report/pungun?tab=c2&chapter='+selected.chapterId});
  await until("!!document.querySelector('[data-reading-notebook]')",'paid fixture answer');
  assert.equal(await run("document.querySelector('[data-reading-notebook] h3').innerText"),selected.question);
  assert.ok(await run("document.querySelector('[data-reading-notebook] .note-answer').innerText.length>60"));
  assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
  fs.writeFileSync(path.join(out,'390-paid-answer.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  paidFixture=false;
  fs.writeFileSync(path.join(out,'value-browser-check.json'),JSON.stringify({savedActualAnswer:true,savedPersonalFacts:true,persistedOnLibrary:true,actualCheckoutExcerpt:true,lockedChapterHidden:true,paidQuestionMatches:true,paidResponse:'explicit local engine fixture; no entitlement or charge in production'},null,2));
'''
s=s.replace('  const personalChecks=[];',insert+'\n  const personalChecks=[];')
(release/'tools/check-value-journey.cjs').write_text(s,encoding='utf-8')
print('Prepared browser coverage and explicit local paid fixture.')
