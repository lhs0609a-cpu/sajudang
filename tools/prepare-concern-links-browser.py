from pathlib import Path
import os
root=Path(__file__).resolve().parents[1]
dst=Path(os.environ['LOCALAPPDATA'])/'sajudang-concern-links-20261007-r1'
s=(dst/'tools/check-turning-points.cjs').read_text(encoding='utf-8')
s=s.replace("choice5:rest?'pause':'compare'","...(rest?{choice5:'pause'}:{})")
s=s.replace('await run("document.querySelector(\'.reading-paid-next button\').click()");', '''await run("document.querySelector('.reading-paid-next').scrollIntoView()");
    assert.ok(await run("document.querySelector('.reading-answer-preview').innerText.length>50"));
    assert.ok(await run("document.documentElement.scrollWidth<=innerWidth"));
    fs.writeFileSync(path.join(out,`${width}-offer-${arm}.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await run("document.querySelector('.reading-paid-next button').click()");''')
s=s.replace("  for(const sid of ['browser-0000000000000000'",'''  await load(390,'love');
  await run("document.querySelector('.first-reading-preview>a.btn').click()");
  await until("!!document.querySelector('[data-turning-point]')",'love contextual reading');
  assert.ok(await run("!document.querySelector('.portrait-lived').innerText.includes('초안')"));
  assert.ok(await run("document.querySelector('.portrait-lived').innerText.includes('상대가 왜 그랬는지')"));
  await run("document.querySelector('.portrait-lived').scrollIntoView()");
  fs.writeFileSync(path.join(out,'390-love.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  checks.push({width:390,concern:'love',contextMatches:true});
  for(const sid of ['browser-0000000000000000' '''.replace("' ","'"))
(dst/'tools/check-concern-links.cjs').write_text(s,encoding='utf-8')
print(dst/'tools/check-concern-links.cjs')
