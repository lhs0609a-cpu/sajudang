from pathlib import Path
import gzip, json

root=Path(__file__).resolve().parents[1]
out=root/'output/first-reading-preview'
with gzip.open(root/'output/dropoff-fixed-10000-20261019/engine/texts-0.jsonl.gz','rt',encoding='utf-8') as f:
    sample=json.loads(next(f))
assert sample['id']==0 and sample['pillars']==['辛亥','庚子','己卯','乙亥']
chart=next(c['text'] for c in sample['free_all'] if c['id']=='chart')
assert '癸 편재' in chart and '乙 편관' in chart
p=out/'index.html'
s=p.read_text(encoding='utf-8')
s=s.replace('첫 해석 시안 01 · 예시 답변으로 구성한 미리보기','첫 해석 시안 02 · 샘플 명식과 예시 답변 · 본인 사주 아님')
start=s.index('<article>')
end=s.index('</article>',start)+len('</article>')
s=s[:start]+'''<article>
<h1>내 사정도 챙기고 싶은데,<br>맡고 나면<br>끝까지 신경 쓰이나요?</h1>
<p>이 명식에서는 <strong>돈과 여유를 살피는 쪽</strong>과 <strong>맡은 일을 책임지는 쪽</strong>을 함께 읽어볼 수 있어요. 무엇을 보고 그렇게 읽었는지부터 짚어볼게요.</p>
<section class="natal" aria-label="해석에 사용한 샘플 명식">
<div class="eyebrow">이번 해석의 출발점</div>
<div class="pillars"><div><small>년주</small><b>辛亥</b><span>신해</span></div><div class="marked"><small>월주</small><b>庚子</b><span>경자</span></div><div class="marked"><small>일주</small><b>己卯</b><span>기묘</span></div><div><small>시주</small><b>乙亥</b><span>을해</span></div></div>
<p class="natal-note">나를 나타내는 기준 글자는 <b>己(기토)</b>예요.<br>이 글자를 기준으로 다른 글자의 역할을 읽습니다.</p>
</section>
<div class="eyebrow">01 · 돈과 여유를 살피는 마음</div>
<h2>“이만큼 쓰고 나면,<br>내게 얼마나 남을까?”</h2>
<p>태어난 달의 <strong>子(자)</strong> 안에는 <strong>癸(계)</strong>가 있어요. 기토에게 이 글자는 돈이나 자원을 다루는 역할인 <strong>편재</strong>에 해당합니다.</p>
<p>이 시안에서는 그 역할을 ‘지금 쓸 수 있는 돈과 남겨둘 여유를 살피는 마음’으로 풀었어요. 도움을 주더라도 내 생활이 유지되는지가 중요할 수 있다는 해석입니다.</p>
<div class="divider"></div>
<div class="eyebrow">02 · 맡은 일을 놓기 어려운 마음</div>
<h2>“그래도 내가 하겠다고<br>했으니까.”</h2>
<p>태어난 날의 <strong>卯(묘)</strong> 안에는 <strong>乙(을)</strong>이 있어요. 기토에게는 책임과 압박을 살피는 역할인 <strong>편관</strong>입니다. 같은 을목이 시간의 윗글자에도 보여요.</p>
<p>이쪽에서는 ‘내가 맡았으면 마무리해야 한다’는 마음을 읽어볼 수 있어요. 부담을 느끼는 것과, 이미 맡은 일을 내려놓는 것은 별개일 수 있는 거죠.</p>
<div class="scene"><p>도울 여유는 따져보고 싶은데,<br>한번 약속하면 내 사정을 뒤로 미루는지.<br><strong>이 두 마음이 부딪히는 순간을 확인하려는 해석이에요.</strong></p></div>
<details class="basis"><summary>다른 글자까지 보면 해석이 달라지나요?</summary><p>네. 월간 庚은 상관, 년간 辛은 식신이에요. 표현하고 직접 행동하는 역할도 함께 있으므로, 이 명식을 ‘남의 요구를 참기만 하는 사람’으로 읽을 수는 없어요.</p><p>여기서는 월지의 편재와 일지·시간의 편관을 비교했습니다. 이 배치만으로 어느 역할이 더 강한지, 실제로 거절을 못 하는지까지 결론 내리지 않습니다.</p></details>
<div class="divider"></div>
<div class="eyebrow">03 · 직접 고른 고민과 연결하면</div>
<h2>돈이 아까운 걸까요,<br>계속 내 몫이 될까 봐<br>부담스러운 걸까요?</h2>
<p>당신이 고른 답은 <strong>“거절하면 서운해할까 봐요”</strong>였어요. 이 마음은 사주에서 알아낸 사실이 아니라, 직접 알려준 내용입니다.</p>
<p>여기에 앞의 해석을 겹쳐보면 한 가지를 더 물을 수 있어요. 도와준 뒤 마음에 남는 게 <strong>줄어든 내 여유</strong>인지, <strong>앞으로도 이어질 책임</strong>인지요.</p>
<p>어느 쪽인지에 따라 다음 풀이가 달라져요. 경험과 다르다면 이 해석을 내려놓고 다른 이유부터 살펴봅니다.</p>
</article>'''+s[end:]
s=s.replace('</style>','''.natal{border:1px solid #dcd7c7;border-radius:14px;padding:20px;margin:26px 0 32px;background:#f0eee4}.pillars{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:16px 0}.pillars div{text-align:center;padding:12px 0;border-radius:8px}.pillars .marked{background:#dfe6d8}.pillars small,.pillars span{display:block;font-size:11px;color:#626d5e}.pillars b{display:block;font-size:24px;letter-spacing:2px;margin:6px 0;font-family:serif}.natal .natal-note{font-size:13px;line-height:1.8;margin:0}.basis{font-size:13px;line-height:1.9;color:#606b5d}.basis summary{cursor:pointer;padding:12px 0;text-decoration:underline;text-underline-offset:4px}.basis p{font-size:13px;margin:12px 0}.eyebrow+h2{margin-top:12px}</style>''')
s=s.replace('선택한 고민을 바탕으로 만든 첫 해석 시안입니다.<br>아직 확인하지 않은 경험이나 마음을 사실로 정하지 않습니다.','1만 건 계산 결과 중 샘플 0의 명식을 사용한 화면 시안입니다.<br>사주 설명은 전통 명리의 해석이며, 실제 성격이나 행동의 원인으로 확인된 것은 아닙니다.')
p.write_text(s,encoding='utf-8')
(out/'source.json').write_text(json.dumps(dict(sample_id=0,pillars=sample['pillars'],calculated_chart=chart,source='output/dropoff-fixed-10000-20261019/engine/texts-0.jsonl.gz',scope='Local editorial prototype; not a personal reading or production release'),ensure_ascii=False,indent=2),encoding='utf-8')
print('Updated preview with verified sample chart')
