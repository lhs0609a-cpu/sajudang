"""A self-contained before/after reader using actual rendered HTML."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/reading-value-20261006'
before=json.loads((OUT/'before-samples.json').read_text(encoding='utf-8'))
after=json.loads((OUT/'after-samples.json').read_text(encoding='utf-8'))
data=json.dumps(dict(before=before,after=after),ensure_ascii=False).replace('<','\\u003c')
css=(ROOT/'apps/web/styles/plain-reading.css').read_text(encoding='utf-8')
html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>성신당 · 첫 풀이와 무료 풀이 검토</title><style>'''+css+'''
*{box-sizing:border-box}body{margin:0;background:#151c17;color:#eee8d8;font:17px/1.9 "Malgun Gothic",sans-serif}
.review-controls{position:sticky;top:0;z-index:5;padding:12px 18px;background:#111a15f5;border-bottom:1px solid #665e42;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
button,select{font:inherit;background:#283328;color:#eee8d8;border:1px solid #807a58;border-radius:7px;padding:7px 12px;cursor:pointer;min-height:44px}
button[aria-pressed=true]{background:#e6cb8d;color:#181e17}main{max-width:780px;margin:30px auto;padding:0 20px}h1{font-size:28px;line-height:1.6}h2{font-size:23px;line-height:1.6}h3{font-size:20px;line-height:1.7}p{word-break:keep-all;overflow-wrap:anywhere}
.conversion-kicker,.note{font-size:13px;color:#c9bc96}.free-cut{padding:24px 0;border-bottom:1px solid #7d75503d}.teaser-answer-link{color:#efdba6}table{width:100%;border-collapse:collapse;font-size:14px}th,td{border:1px solid #7d755066;padding:10px;overflow-wrap:anywhere}a{color:#e6cc91}#stats{font-size:13px;color:#c5c6b2}details{font-size:14px}.free-cut li{margin:8px 0}
</style><div class="review-controls"><select id="pick" aria-label="고민 선택"></select><button id="before" aria-pressed="false">수정 전</button><button id="after" aria-pressed="true">수정 후</button><button id="preview" aria-pressed="true">첫 풀이</button><button id="free" aria-pressed="false">무료 전체</button></div>
<main><p class="note">합성 출생 정보로 생성한 실제 출력 · 1993.11.25 / 출생 시간 모름 / 풍운도령</p><h1>아프게 짚고, 끝까지 풀어주는 풀이</h1><p id="stats"></p><div id="reading"></div></main>
<script>const data='''+data+''';let version='after',mode='preview';const names={money:'돈',work:'일',love:'연애',people:'사람 관계',dir:'진로',health:'회복과 생활',real_estate:'부동산'};const labels={spine_depth:'내 고민의 답 · 사례와 실제로 꺼낼 말',concern_scale:'내 고민을 다섯 방향에서 분석하면',concern_turn:'올해의 흐름',spine_scene:'현재와 다음 대운',lens_bridge:'상담자의 추가 관점'};
const pick=document.querySelector('#pick');pick.innerHTML=data.after.map((s,i)=>`<option value="${i}">${names[s.concern]}</option>`).join('');
function render(){const s=data[version][Number(pick.value)],box=document.querySelector('#reading');box.className=mode==='preview'?'first-reading-preview':'free-reading-story';box.innerHTML=mode==='preview'?s.previews.map(p=>`<section class="first-reading-preview-card"><p class="conversion-kicker">${p.label}</p>${p.html}</section>`).join(''):Object.entries(s.cuts).map(([k,v])=>`<section class="free-cut" id="${{spine_depth:'free-core',spine_scene:'free-period',lens_bridge:'free-perspective'}[k]||k}"><h2>${labels[k]}</h2>${v}</section>`).join('');document.querySelector('#stats').textContent=(version==='after'?'수정 후':'수정 전')+' · '+(mode==='preview'?'첫 풀이':'무료 풀이 전체');for(const id of ['before','after','preview','free'])document.getElementById(id).setAttribute('aria-pressed',String(id===version||id===mode));}
for(const id of ['before','after'])document.getElementById(id).onclick=()=>{version=id;render()};for(const id of ['preview','free'])document.getElementById(id).onclick=()=>{mode=id;render()};pick.onchange=render;document.querySelector('#reading').onclick=e=>{const a=e.target.closest('a');if(a&&a.getAttribute('href').startsWith('/pay')){e.preventDefault();const hash=new URL(a.href).hash;mode='free';render();document.querySelector(hash)?.scrollIntoView()}};render();</script></html>'''
(OUT/'review.html').write_text(html,encoding='utf-8')
print(OUT/'review.html')
