"""Generate synthetic editorial evidence without accounts, payments or deployment."""
import json
import re
import sys
from datetime import date
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.rule_reading import RuleContext
from engine.first_reading_teaser import segment
from engine.concern_reading import NAMES, present_hook_segments
from engine.reading_context import FOCUS
from engine.guard import SAFE_FALLBACK

OUT = ROOT / 'output/counselor-continuity-20261023'
if '--out' in sys.argv:
    OUT = ROOT / sys.argv[sys.argv.index('--out') + 1]


def plain(value):
    return re.sub(r'\s+', ' ', unescape(re.sub('<[^>]*>', ' ', value))).strip()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = [(c, label, {}) for c, label in NAMES.items()] + [
        ('money', '급여', {'choice': 'pay'}),
        ('money', '저축', {'choice3': 'keep'}),
        ('money', '투자', {'choice': 'invest'}),
        ('work', '시험', {'choice': 'exam'}),
    ]
    rows, errors = [], []
    for birth in [(1993, 11, 25), (1984, 4, 5)]:
        f = build_features(build_chart(*birth, None, None, 'F', False), as_of=date(2026, 10, 23))
        for lens in FOCUS:
            for concern, label, topic in cases:
                ctx = RuleContext(f, lens, concern, topic)
                free = build_report(f, 'synthetic-continuity-review', lens, 'free', concern, extras={'topic': topic})
                first = present_hook_segments(ctx, [])
                core = next(c['reader_html'] for c in free['cuts'] if c['id'] == 'spine_depth')
                offer = (free.get('free_journey') or {}).get('paid')
                preview, entitled = '', ''
                if offer:
                    locked = next(c for c in free['locked'] if c['id'] == offer['chapter_id'])
                    preview = plain(locked['reader_teaser'])
                    paid = build_report(f, 'synthetic-continuity-review', lens, locked['need_tier'], concern, extras={'topic': topic})
                    entitled = next(c['reader_html'] for c in paid['cuts'] if c['id'] == offer['chapter_id'])
                    if preview not in plain(entitled):
                        errors.append([birth, lens, label, 'preview_not_in_paid'])
                if SAFE_FALLBACK in core or SAFE_FALLBACK in str(first) or SAFE_FALLBACK in entitled:
                    errors.append([birth, lens, label, 'guard_fallback'])
                rows.append(dict(birth=birth,lens=lens,name=free['lens']['name'],concern=concern,label=label,
                    topic=topic,price=free['lens']['price'],
                    first=[plain(s.get('reader_html',s['html'])) for s in first],
                    raw_first=[plain(segment(ctx,s)['html']) for s in ('portrait','0','2')],
                    core=plain(core),offer=offer,preview=preview,
                    paid_excerpt=plain(entitled)[:1800]))
        print(f'Generated {len(rows)} cases', flush=True)
    counts=[]
    for birth in [(1993,11,25),(1984,4,5)]:
        for concern in NAMES:
            group=[r for r in rows if tuple(r['birth'])==birth and r['concern']==concern and not r['topic']]
            counts.append(dict(birth=birth,concern=concern,distinct=len({tuple(r['raw_first']) for r in group})))
    stats=dict(cases=len(rows),preview_checks=sum(bool(r['offer']) for r in rows),errors=errors,
        distinct_first_triplets=counts,synthetic=True,actual_purchase_rate_measured=False,
        scope='Current source, two female births with unknown time; seven concerns and four additional topic routes. Not an exhaustive input population or deployed browser check.')
    (OUT/'samples.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'checks.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    write_review(rows,stats)
    print(json.dumps(stats,ensure_ascii=False),flush=True)
    if errors:raise SystemExit(1)


def write_review(rows,stats):
    errors=stats['errors']
    intro='''<h1>첫풀이 → 무료 답 → 유료 비교</h1><p>2026-10-23 · 설계와 구현 검토본 · 운영 배포 전</p>
<h2>구현한 설계</h2><ol><li>풍운도령은 개인별 자기이해 흐름을 유지하고, 세 번째 카드에서 상황별 첫 행동을 실제로 보여줍니다.</li>
<li>나머지 19명은 서로 다른 질문·대표 장면·판단 기준·첫 행동을 갖습니다. 같은 사주의 공통 판단 조건은 보존하고 상담자의 관점을 그 위에 적용합니다.</li>
<li>무료 핵심 첫머리에서 그 상담자의 질문에 답합니다. 계산 근거와 공통 사례는 펼쳐 읽도록 두어 같은 설명의 반복을 줄였습니다.</li>
<li>유료에서는 무료의 첫 행동 다음에 확인된 사실을 기준으로 두 선택과 재검토 조건을 비교합니다. 안내 문구만 고치지 않고 실제 유료 챕터에도 같은 비교를 넣었습니다.</li>
<li>유료 미리보기는 그 챕터에서 추출합니다. 풍운도령의 답변 전 안내는 고민별 질문으로 나누고 예시임을 명시했습니다.</li></ol>
<h2>추가 수정</h2><ol><li>사주 구성과 직접 고른 답에 따라 확인 순서와 유료 선택 비교가 달라집니다. 실제 입력을 확정된 생활 사실로 확대하지 않습니다.</li><li>11개 고민에 대해 실행 후 상대의 답이나 결과에 따라 다음 행동을 나눴습니다. 직접 고른 이유와 실행안을 유료 본문에서 함께 정리합니다.</li><li>맞지 않는다고 답한 사주 해석이 무료 화면에 다시 나타나던 문제를 수정했습니다.</li><li>무료와 유료의 중복 사례를 줄이고 요약 문장을 실제 핵심 답과 맞췄습니다.</li></ol>
<h2>검증 범위</h2><p>합성 출생정보 2종 × 상담자 20명 × 고민·세부 상황 11종. 실제 결제나 배포는 하지 않았습니다. 같은 방법의 문구가 서로 다른 사람에게도 나올 수 있으며 상담 방법의 차이를 개인의 확인된 성향으로 주장하지 않습니다. 자동 검증은 구매 전환율이나 만족도 점수가 아닙니다.</p>
<h2>대표 구현 결과</h2><p>첫풀이 세 카드, 무료 핵심, 실제 유료 안내와 미리보기입니다. 본문 텍스트 비교이며 앱의 접힘 상태와 화면 배치를 그대로 재현한 것은 아닙니다.</p>'''
    cards=[]
    f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,23))
    for row in [r for r in rows if r['birth']==[1993,11,25] or tuple(r['birth'])==(1993,11,25)]:
        if row['concern']!='money' or row['topic']:continue
        report=build_report(f,'synthetic-review-display',row['lens'],'free','money')
        core=next(c['reader_html'] for c in report['cuts'] if c['id']=='spine_depth')
        first=present_hook_segments(RuleContext(f,row['lens'],'money'),[])
        opening=''.join(s.get('reader_html',s['html']) for s in first)
        # Retain semantic paragraphs and collapsed evidence, remove large app payloads.
        core=re.sub(r'\sdata-self-reading="[^"]*"','',core)
        opening=re.sub(r'\sdata-self-reading="[^"]*"','',opening)
        cards.append('<details data-review-card'+(' open' if row['lens'] in ('baegun','haengsu') else '')+'><summary>'+escape(row['name'])+' · '+format(row['price'],',')+'원</summary><div class="columns"><article><h3>첫풀이</h3>'+opening+'</article><article><h3>무료 핵심</h3>'+core+'</article><article><h3>이어지는 유료 질문</h3><p>'+escape((row['offer'] or {}).get('question','이 상담자는 무료입니다.'))+'</p><blockquote>'+escape(row['preview'])+'</blockquote><h4>결제 후 추가로 읽을 내용</h4>'+''.join('<p>'+escape(s)+'</p>' for s in (row['offer'] or {}).get('answer_points',[]))+'</article></div></details>')
        if row['paid_excerpt']:
            excerpt='<details><summary>실제 유료 본문 발췌 · 앞 1,800자</summary><p>'+escape(row['paid_excerpt'])+'</p></details>'
            cards[-1]=cards[-1].replace('</article></div></details>',excerpt+'</article></div></details>')
    style='body{max-width:1450px;margin:36px auto;padding:20px;background:#f7f5ef;color:#23382d;font:16px/1.85 system-ui}h1,h2,h3{line-height:1.45}article h2{font-size:23px}article h3{font-size:19px}li{margin:10px 0}details{background:white;border:1px solid #cbd7cc;padding:20px;margin:18px 0}article details{padding:12px;background:#f8faf5;font-size:14px}summary{cursor:pointer;font-weight:700}.columns{display:grid;grid-template-columns:1fr 1fr 1fr;gap:25px}p{overflow-wrap:anywhere}.first-reading-teaser{padding-bottom:20px;margin-bottom:22px;border-bottom:1px solid #dce2d8}blockquote{margin:0;padding:18px;background:#eef3e9}small{color:#5a695e}@media(max-width:850px){.columns{grid-template-columns:1fr}}'
    page='<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>상담자별 풀이 구현 검토</title><style>'+style+'</style>'+intro+'<p><b>'+str(len(rows))+'개 결과 · 미리보기 대조 '+str(stats['preview_checks'])+'건 · 검출 오류 '+str(len(errors))+'건</b></p>'+''.join(cards)+'</html>'
    (OUT/'review.html').write_text(page,encoding='utf-8')


if __name__=='__main__':
    if '--render-only' in sys.argv:
        write_review(json.loads((OUT/'samples.json').read_text(encoding='utf-8')),json.loads((OUT/'checks.json').read_text(encoding='utf-8')))
    else:main()
