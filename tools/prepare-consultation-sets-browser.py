from pathlib import Path
import os
dst=Path(os.environ['LOCALAPPDATA'])/'sajudang-consultation-sets-20261007-r1'
s=(dst/'tools/check-concern-links.cjs').read_text(encoding='utf-8')
s=s.replace("await run(\"document.querySelector('.portrait-lived').scrollIntoView()\");", "await run(\"document.querySelectorAll('.portrait-lived h3')[2].scrollIntoView()\");\n  assert.ok(await run(\"document.querySelector('.portrait-lived').innerText.includes('네 사정은 더 듣고 싶어')\"));\n  assert.ok(await run(\"!document.querySelector('.portrait-lived').innerText.includes('많이 표현하는데')\"));")
needle="  for(const sid of ['browser-0000000000000000'"
extra='''  birth={...birth,year:1984,month:4,day:19};
  const second=await fetch(api+'/v1/chart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(birth)});
  assert.ok(second.ok);chart=await second.json();
  await load(390,'people');
  await run("document.querySelector('.first-reading-preview>a.btn').click()");
  await until("!!document.querySelector('[data-turning-point]')",'authority consultation');
  assert.ok(await run("document.querySelector('.portrait-lived').innerText.includes('제가 결정할 범위')"));
  assert.ok(await run("!document.querySelector('.portrait-lived').innerText.includes('지금 일정으로는')"));
  assert.ok(await run("!document.querySelector('.reading-additional-cases').open"));
  await run("document.querySelectorAll('.portrait-lived h3')[2].scrollIntoView()");
  fs.writeFileSync(path.join(out,'390-authority.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  checks.push({width:390,concern:'people',authorityResponseMatches:true,additionalExamplesFree:true});
'''
assert needle in s
s=s.replace(needle,extra+needle)
(dst/'tools/check-consultation-sets.cjs').write_text(s,encoding='utf-8')
