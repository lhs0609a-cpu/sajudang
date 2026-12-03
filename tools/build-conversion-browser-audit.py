"""Reuse the local CDP harness, with diagnostic assertions rather than payment."""
from pathlib import Path
source=Path('tools/check-reading95.cjs').read_text(encoding='utf-8')
prefix=source.split('  for(const width of [320,390,1366]){')[0]
prefix=prefix.replace("output/reading95-20261016", "output/conversion-audit-20261019/browser")
body=r'''
  for(const width of [320,390,1366]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:width<600});
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('.free-reading-comparison') && !!document.querySelector('.free-reading-journey')",'free loaded');
   await pause(1500);
   const base=await run(`({
    brokenAnchors:Array.from(document.querySelectorAll('a[href^="#"]')).map(a=>({label:a.textContent.trim(),href:a.getAttribute('href')})).filter(a=>a.href.length>1&&!document.getElementById(decodeURIComponent(a.href.slice(1)))),
    notePresent:!!document.getElementById('self-knowledge-note'),
    mainOfferPresent:!!document.querySelector('.reading-paid-next'),
    overflow:document.documentElement.scrollWidth>innerWidth
   })`);
   await run("document.querySelector('.free-reading-comparison > summary').click()");
   const afterRead=await run("({comparisonArticles:document.querySelectorAll('.free-reading-comparison article').length,mainOfferPresent:!!document.querySelector('.reading-paid-next')})");
   await run("document.querySelector('.free-reading-journey').scrollIntoView({block:'start'})");await shot(`${width}-unanswered-footer.png`);
   await run("document.querySelector('[data-current-problem-form] [role=group] button').click()");
   await until("document.querySelectorAll('[data-current-problem-form] [role=group]').length===2",'reasons');
   await run("document.querySelectorAll('[data-current-problem-form] [role=group]')[1].querySelector('button').click()");
   await until("!!document.querySelector('.reading-paid-next')",'selected offer');
   const selected=await run("({text:document.querySelector('[data-current-problem-result]').innerText,offer:document.querySelector('.reading-paid-next').innerText,buttonsBeforeOffer:Array.from(document.querySelectorAll('button')).filter(b=>b.getClientRects().length&&(b.compareDocumentPosition(document.querySelector('.reading-paid-next'))&Node.DOCUMENT_POSITION_FOLLOWING)).length})");
   await run("document.querySelector('.reading-paid-next').scrollIntoView({block:'start'})");await shot(`${width}-selected-offer.png`);
   await run("document.querySelector('.reading-paid-next button').click()");
   await until("!!document.querySelector('.checkout-jump')",'price page');
   const checkout=await run("({url:location.href,text:document.body.innerText})");
   await send('Page.navigate',{url:origin+'/pay?step=d0'});
   await until("!!document.querySelector('[data-current-problem-result=a]')",'restored');
   await run("Array.from(document.querySelectorAll('.reading-feedback-options button')).find(b=>b.textContent==='내 경험과 달라요').click()");
   await until("!!document.querySelector('[data-current-problem-result=unconfirmed]')",'mismatch');
   const mismatch=await run("({replyPresent:document.body.innerText.includes('맞지 않는 관점은 제외했습니다'),result:document.querySelector('[data-current-problem-result]').innerText,feedbackPresent:!!document.querySelector('.reading-feedback-options')})");
   await run("Array.from(document.querySelectorAll('[data-current-problem-form] button')).find(b=>b.textContent.includes('답 지우기')).click()");
   await run("window.originalSetItem=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k.startsWith('sd.self.'))throw new DOMException('audit storage denied','QuotaExceededError');return window.originalSetItem.call(this,k,v)};document.querySelector('[data-current-problem-form] [role=group] button').click()");
   const storage=await run("({failureNoticeVisible:document.body.innerText.includes('저장하지 못했습니다'),selectedVisible:!!document.querySelector('[data-current-problem-form] button[aria-pressed=true]')})");
   await run("Storage.prototype.setItem=window.originalSetItem;Array.from(document.querySelectorAll('[data-current-problem-form] button')).find(b=>b.textContent.includes('답 지우기')).click()");
   checks.push({width,base,afterRead,selected,checkout,mismatch,storage});
  }
  fs.writeFileSync(path.join(out,'findings.json'),JSON.stringify({origin,checks,errors,actualPaymentExecuted:false},null,2));
  console.log(JSON.stringify(checks.map(c=>({width:c.width,brokenAnchors:c.base.brokenAnchors,unansweredMainOffer:c.afterRead.mainOfferPresent,mismatchReplyPresent:c.mismatch.replyPresent,buttonsBeforeOffer:c.selected.buttonsBeforeOffer}))));
 }finally{if(ws)ws.close();browser.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
'''
Path('tools/check-conversion-audit-20261019.cjs').write_text(prefix+body,encoding='utf-8')
