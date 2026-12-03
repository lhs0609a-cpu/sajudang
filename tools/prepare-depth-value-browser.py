from pathlib import Path
import os
dst=Path(os.environ['LOCALAPPDATA'])/'sajudang-depth-value-20261007-r1'
s=(dst/'tools/check-consultation-sets.cjs').read_text(encoding='utf-8')
needle="  for(const sid of ['browser-0000000000000000'"
extra='''  assert.ok(await run("!!document.querySelector('[data-natal-distinction]')"));
  await run("document.querySelector('[data-natal-distinction]').scrollIntoView()");
  fs.writeFileSync(path.join(out,'390-natal-distinction.png'),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  const paidFixture=JSON.parse(fs.readFileSync(path.join(out,'samples.json'),'utf8'))[2].after.paid;
  for(const width of [320,390,1366]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<600});
    await run(`document.querySelector('.personal-portrait').innerHTML=${JSON.stringify(paidFixture)}`);
    await run("document.querySelector('[data-paid-route]').scrollIntoView()");
    assert.ok(await run("document.querySelector('[data-paid-route]').innerText.includes('판단을 바꿔야')"));
    assert.ok(await run('document.documentElement.scrollWidth<=innerWidth'));
    fs.writeFileSync(path.join(out,`${width}-paid-chapter-fixture.png`),Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
    checks.push({width,paidChapterFixture:true,realPageStyles:true,overflow:false,paymentExecuted:false});
  }
'''
assert needle in s
s=s.replace(needle,extra+needle)
s=s.replace('Both real candidate arms, isolated API only; all payment endpoints disabled','8 application flow cases plus 3 generated paid-chapter HTML fixtures rendered in the real page; isolated API; no payment executed')
(dst/'tools/check-depth-value.cjs').write_text(s,encoding='utf-8')
