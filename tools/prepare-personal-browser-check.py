"""Reuse the payment-disabled real-browser harness with portrait-specific checks."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'tools/check-reading-value-candidate.cjs').read_text(encoding='utf-8')
s=s.replace("'output/reading-value-20261006'","'output/personal-reading-20261006'")
s=s.replace('sajudang-kkruobkor-fewfs-projects-83cc0821.vercel.app','sajudang-btd161tms-fewfs-projects-83cc0821.vercel.app')
s=s.replace('sajudang-journey-copy-20261006-r2','sajudang-personal-reading-20261006-r2')
s=s.replace('const birth={','let birth={').replace('const chart=await response.json()','let chart=await response.json()')
s=s.replace("assert.equal(await run(\"document.querySelectorAll('[data-free-chapter]').length\"),5);",'''assert.equal(await run("document.querySelectorAll('[data-free-chapter]').length"),5);
    assert.ok(await run("!!document.querySelector('[data-personal-portrait]')"));
    assert.equal(await run("document.querySelectorAll('.free-reading-supplement:not([open])').length"),3);
    await run("document.querySelector('.free-reading-index a[href=\\\"#free-core\\\"]').click()");
    await until("location.hash==='#free-core'",'personal core anchor');
    assert.ok(await run("document.querySelector('.portrait-verdict').innerText.length>15"));
    if(concern==='money')fs.writeFileSync(path.join(out,`${width}-personal-core.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
''')
insert='''  const personalChecks=[];
  const samples=JSON.parse(fs.readFileSync(path.join(out,'samples.json'),'utf8'));
  for(const sample of samples.slice(0,5)) {
   const [year,month,day]=sample.birth.slice(0,10).split('-').map(Number);
   const time=sample.birth.match(/(\\d{2}):00/);
   birth={year,month,day,hour:time?Number(time[1]):null,minute:time?0:null,sex:sample.birth.endsWith('여성')?'F':'M',hour_known:!!time,birth_city:'서울'};
   const response=await fetch(api+'/v1/chart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(birth)});
   assert.ok(response.ok);chart=await response.json();
   await load(390,'money');
   await run("document.querySelector('.teaser-answer-link[href$=\\\"#free-core\\\"]').click()");
   await until("!!document.querySelector('.portrait-verdict')",'new birth personalised');
   const title=await run("document.querySelector('.portrait-verdict').innerText");
   assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
   personalChecks.push({birth:sample.birth,pattern:sample.pattern,title});
  }
  assert.ok(new Set(personalChecks.map(x=>x.title)).size>=4,'different chart patterns must have different first conclusions');
  fs.writeFileSync(path.join(out,'personal-browser-check.json'),JSON.stringify({origin,personalChecks,errors},null,2));
'''
s=s.replace('  const copyChecks=[];',insert+'  const copyChecks=[];')
s=s.replace("path.join(out,'review.html')","path.join(out,'compare.html')")
s=s.replace("document.querySelectorAll('#pick option').length===7","document.querySelectorAll('#left option').length>=10")
s=s.replace("path.join(out,'review.png')","path.join(out,'compare.png')")
(ROOT/'tools/check-personal-reading.cjs').write_text(s,encoding='utf-8')
print('Prepared personalisation browser check.')
