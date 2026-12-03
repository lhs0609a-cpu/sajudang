/** Browser-context checks, deliberately separate from human UX ratings. */
module.exports=function measureExperience(){
 const seen=e=>{
  // Chromium may retain nonzero layout boxes inside a closed <details>.
  // Only its first summary is actually shown or offered as an action.
  for(let p=e.parentElement;p;p=p.parentElement){
   if(p.tagName==='DETAILS'&&!p.open){const summary=[...p.children].find(c=>c.tagName==='SUMMARY');if(!summary?.contains(e))return false;}
  }
  const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&r.top>=0&&r.bottom<=innerHeight&&s.visibility!=='hidden'&&s.display!=='none'&&Number(s.opacity)>.5;
 };
 const controls=[...document.querySelectorAll('button,input:not([type=hidden]),select,textarea,summary,a.btn')].filter(seen).filter(e=>!e.disabled);
 const name=e=>(e.getAttribute('aria-label')||e.innerText||e.labels?.[0]?.innerText||e.getAttribute('title')||'').trim();
 const data=controls.map(e=>{const r=e.getBoundingClientRect();const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {tag:e.tagName,label:name(e).slice(0,90),width:Math.round(r.width),height:Math.round(r.height),reachable:!!hit&&(e===hit||e.contains(hit)),named:!!name(e),minimum:r.width>=24&&r.height>=24,comfortable:r.width>=44&&r.height>=44};});
 const fixed=[...document.querySelectorAll('.sound-float,.account-bar,.seats-shortcut,.fortune-shortcut,.journey-guide')].filter(e=>seen(e)&&getComputedStyle(e).position==='fixed');
 const walker=document.createTreeWalker(document.querySelector('.phone .scr')||document.body,NodeFilter.SHOW_TEXT);let node;const covered=[];
 while(node=walker.nextNode()){
  if(!node.textContent.trim()||node.parentElement.closest('script,style,button,summary,nav,details:not([open])'))continue;
  const range=document.createRange();range.selectNodeContents(node);
  for(const r of range.getClientRects()){
   if(r.top<0||r.bottom>innerHeight||r.width<4||r.height<4)continue;
   if(fixed.some(e=>{const x=e.getBoundingClientRect();return r.right>x.left&&r.left<x.right&&r.bottom>x.top&&r.top<x.bottom}))covered.push(node.textContent.trim().slice(0,70));
  }
 }
 return {url:location.href,screen:document.querySelector('[data-screen]')?.getAttribute('data-screen'),width:innerWidth,height:innerHeight,
  overflow:document.documentElement.scrollWidth>innerWidth+1,controls:data,covered_text:[...new Set(covered)],
  broken_images:[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src),
  visible_chars:(document.querySelector('.phone .scr')?.innerText||'').length,
  unnamed_debug:controls.filter(e=>!name(e)).map(e=>({html:e.outerHTML,parent:e.parentElement?.outerHTML.slice(0,1800)})),
  method:'viewport DOM geometry; no human task-completion or WCAG certification'};
};
