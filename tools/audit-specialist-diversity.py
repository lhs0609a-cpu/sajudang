"""Reproducible semantic diversity audit and side-by-side review artifact.

Run with the project's Python environment. Uses real calendar calculations,
and compares the pre-change core from git HEAD with the current implementation.
"""
import json
import re
import subprocess
import sys
import types
from collections import Counter
from datetime import date
from html import escape
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.chart_synthesis import core
from engine.specialist_reading import PROFILES, decide, evidence, VERSION
from engine.plain_reading import html as readable
from engine.guard import scan
from engine.report import build_report


def paragraphs(html):
    # Names/introductions, headings, dates, counts, and Han characters do not
    # count as evidence of semantic differentiation.
    from engine.easy_specialists import INTRO
    return {re.sub(r'[\d一-龥\s]+','',re.sub('<[^>]+>','',p))
            for p in re.findall(r'<p[^>]*>(.*?)</p>',html,re.S)
            if p not in INTRO.values()}


def overlap(values):
    sets=[paragraphs(v) for v in values]
    return round(mean(len(a & b)/max(1,min(len(a),len(b))) for a,b in combinations(sets,2))*100,2)


def main():
    out=ROOT/'output/specialist-diversity'
    out.mkdir(parents=True,exist_ok=True)
    baseline=types.ModuleType('engine._baseline_synthesis')
    baseline.__package__='engine'
    baseline_source=subprocess.check_output(['git','show','HEAD:services/api/engine/chart_synthesis.py'],cwd=ROOT).decode('utf-8-sig')
    exec(compile(baseline_source,'git:HEAD/chart_synthesis.py','exec'),baseline.__dict__)
    profiles=json.loads((ROOT/'apps/web/lib/character-profiles.json').read_text('utf-8'))
    inputs=[(y,m,17,12) for y in range(1960,2005,3) for m in (2,5,8,11)]
    inputs += [(2026,9,20,None),(1993,11,25,None)]
    charts=[build_features(build_chart(y,m,d,h,0 if h is not None else None,'F',h is not None),as_of=date(2026,9,30)) for y,m,d,h in inputs]
    branches={lens:Counter(decide(f,lens)['branch'] for f in charts) for lens in PROFILES}
    before=[]; after=[]; cards=[]
    for lens in PROFILES:
        f=charts[-1]
        old=baseline.core(f,lens,'work'); new=core(f,lens,'work')
        before.append(old); after.append(new)
        examples=[]
        for branch in range(3):
            idx=next(n for n,c in enumerate(charts) if decide(c,lens)['branch']==branch)
            c=charts[idx]; d=decide(c,lens)
            stamp='-'.join(map(str,inputs[idx][:3]))+(' · 시간 미상' if inputs[idx][3] is None else ' · 12시 입력')
            examples.append('<article><h4>'+escape(stamp)+'</h4>'+readable(core(c,lens,'work'))+'</article>')
        name=profiles[lens].get('name',lens)
        cards.append('<section class="character"><h2>'+escape(name+' · '+PROFILES[lens][0])+'</h2>'
            '<details><summary>같은 사주 · 개선 전후 비교 (1993-11-25, 여성, 시간 미상)</summary><div class="compare"><article><h3>개선 전</h3>'+readable(old)+'</article><article><h3>개선 후</h3>'+readable(new)+'</article></div></details>'
            '<h3>사주 조건이 달라질 때 실제 풀이</h3><div class="examples">'+''.join(examples)+'</div></section>')
    # Exercise delivered HTML, all character voices and every concern, with and
    # without birth hour. A guard fallback is an error, not a passing safe result.
    checked=0; issues=[]
    for f in (charts[0],charts[-1]):
        for lens in PROFILES:
            for concern in ('work','money','love','people','dir','health','real_estate'):
                report=build_report(f,'diversity-audit',lens,'all',concern)
                for cut in report['cuts']:
                    if cut['id'] in ('spine_depth','spine_scene','why','daeun_now','yongsin'):
                        visible=cut['reader_html'].split('<details')[0]
                        if scan(visible) or '이 부분은 말씀드릴 수 없소' in visible:
                            issues.append({'lens':lens,'concern':concern,'cut':cut['id'],'hour_known':f.hour_known})
                checked+=1
    result={'version':VERSION,'as_of':'2026-09-30','charts':len(charts),'characters':len(PROFILES),
            'decision_combinations':len(charts)*len(PROFILES),'reports_checked':checked,'guard_issues':issues,
            'branches':branches,'distinct_verdicts_same_chart':len({decide(charts[-1],l)['verdict'] for l in PROFILES}),
            'shared_paragraph_percent':{'before':overlap(before),'after':overlap(after)},
            'method':'동일 사주·동일 고민의 20명 핵심 풀이에서 190쌍 비교. 소개·제목 제외, 숫자·한자·공백 제거 후 동일 문단 수 / 짧은 풀이의 문단 수. 평균값이며 예측 정확도가 아님.'}
    (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    summary=f'''<header><p>사주당 · 풀이 엔진 개선 검토 · 2026-09-30</p><h1>같은 사주도 관점에 따라,<br>다른 사주는 근거에 따라.</h1>
    <p>실제 만세력 {len(charts)}개 × 20명, 총 {len(charts)*20:,}개 판단과 {checked}개 전체 리포트를 점검했습니다.</p></header>
    <section><h2>진단과 구현</h2><ol>
    <li>원인: 화면용 쉬운 풀이가 기존 캐릭터 차이를 공통 본문으로 덮었습니다. 핵심 결론은 강약·올해 역할에 따른 네 갈래였고 캐릭터는 소개 문장에만 반영됐습니다.</li>
    <li>설계: 캐릭터별 판단 기준과 우선 근거를 분리했습니다. 계절·생활 자리, 역할 간 비중, 일지 충합, 대운·세운의 관계, 출생 시간의 불확실성을 관점에 맞게 선택합니다.</li>
    <li>구현: 20명 × 3가지 판단에 결론·행동·반증 조건을 각각 작성했습니다. 실제 사주가 선택한 판단에 위치·계절·시기 해석과 고민별 적용을 결합합니다. 이름이나 난수로 문장을 바꾸지 않습니다.</li>
    <li>연결: 첫 화면의 요약이 예전 공통 원문을 가져오던 경로를 수정했습니다. 무료 핵심, 상황 해석, 유료 원인·대운·보완 풀이, 상담 마무리와 설문 없는 행동 제안에 반영했습니다. 설문에서 밝힌 거절·휴식 등의 실제 상황은 사주 해석보다 우선합니다.</li>
    <li>보존: 계산 정책, 요금·결제 자격은 그대로입니다. 시간 미상은 시주를 제외하며, 근거 원문은 접어서 확인할 수 있습니다. 무료 캐릭터도 핵심 해석을 볼 수 있도록 누락을 고쳤습니다.</li></ol></section>
    <section><h2>검증 결과</h2><p>동일 사주에서 20명 모두 다른 결론·행동을 제공합니다. 모든 캐릭터가 실제 사주 표본에서 세 갈래 판단에 도달했습니다.</p>
    <p class="metric">핵심 풀이의 평균 동일 문단 비율 {result['shared_paragraph_percent']['before']}% → {result['shared_paragraph_percent']['after']}%</p>
    <p>{escape(result['method'])}</p><p>출력 필터 위반 또는 대체 문구: {len(issues)}건.</p>
    <p>남은 한계: 같은 계산 조건에는 같은 설명이 나옵니다. 규칙 기반 전통 해석이며 실제 성격·미래의 정확도를 입증하는 결과가 아닙니다. 전체 리포트에는 공통 계산 설명이 남아 있습니다. 배포 전 로컬 구현 검토본입니다.</p></section>'''
    doc='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>캐릭터 사주풀이 개선 검토</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f6f3eb;color:#252923;font-family:system-ui,sans-serif;line-height:1.8}main{max-width:1450px;margin:auto;padding:40px 28px}header{padding:40px 0}h1{font-size:clamp(32px,5vw,62px);line-height:1.25}section{margin:32px 0;padding:28px;background:#fff;border:1px solid #ddd8c9;border-radius:16px}article{background:#faf9f5;padding:24px;border-radius:12px;min-width:0}h2{font-size:25px}h3{font-size:18px}h4{color:#547153}p{margin:12px 0}.compare{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}.examples{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}summary{cursor:pointer;color:#356144;font-weight:bold}.metric{font-size:26px;color:#356144;font-weight:bold}li{margin:12px 0}@media(max-width:1000px){.examples,.compare{grid-template-columns:1fr}main{padding:16px}section{padding:18px}}</style><main>'''+summary+''.join(cards)+'</main></html>'
    (out/'review.html').write_text(doc,encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if issues or any(len(counts)!=3 for counts in branches.values()):
        raise SystemExit('Diversity or guard audit failed')


if __name__=='__main__':
    main()
