"""Postprocess saved prose and append observed evidence to the offline report."""
import collections,gzip,hashlib,json,re
from html import escape
from pathlib import Path
out=Path('output/distinct-readings-10000-20261016/full')
result=json.loads((out/'results.json').read_text(encoding='utf-8'))
observed=json.loads((out.parent/'observed-reading-cohort.json').read_text(encoding='utf-8'))
topics=collections.defaultdict(lambda:dict(count=0,first=collections.Counter(),selected=collections.Counter()))
first_body=collections.Counter();seen=set();rows=0
for file in sorted(out.glob('texts-*.jsonl.gz')):
 with gzip.open(file,'rt',encoding='utf-8') as f:
  for line in f:
   r=json.loads(line);assert r['id'] not in seen;seen.add(r['id']);rows+=1
   body=re.sub(r'이 모습을 먼저 읽은 근거\n.*?(?=겉모습과 속마음 이어 읽기)', '', r['first'], flags=re.S)
   key=hashlib.sha256(body.encode()).hexdigest();first_body[key]+=1
   topics[r['topic']]['count']+=1;topics[r['topic']]['first'][key]+=1;topics[r['topic']]['selected'][r['free_selected']]+=1
assert rows==result['engine_success']
analysis=dict(read_back_rows=rows,first_without_basis_unique=len(first_body),first_without_basis_largest_group=max(first_body.values(),default=0),topics={k:dict(count=v['count'],first_without_basis_unique=len(v['first']),selected_unique=len(v['selected']),selected_largest_group=max(v['selected'].values(),default=0)) for k,v in topics.items()},observed=observed,main_conclusion='Distinct four-pillar inputs do not imply distinct personalized interpretations. Current situation/reason core text is template-based; human dropout remains unknown for this release.')
(out/'analysis.json').write_text(json.dumps(analysis,ensure_ascii=False,indent=2),encoding='utf-8')
add='<h2>시뮬레이션에 넣은 가정 확률</h2><p>첫풀이 화면에 들어온 1만 명을 시작점으로 삼았습니다. 방문·생년월일 입력 전 이탈은 제외합니다. 사주를 보고 이 확률을 추정한 것이 아닙니다. 동일한 난수 표본으로 가정만 바꿨으며 보수·중간·낙관은 신뢰구간이나 실제 예측의 상하한이 아닙니다.</p><table><tr><th>가정</th><th>첫풀이 완료</th><th>그중 무료 진입</th><th>그중 핵심 읽기 완료</th></tr>'
for s in result['scenarios']:add+='<tr><td>'+s['label']+'</td>'+''.join('<td>'+str(round(r['assumed_pass_rate']*100))+'%</td>' for r in s['stages'])+'</tr>'
add+='</table><h2>추가 검증: 사주 근거 문단을 제외한 첫풀이</h2><p>사주 근거 문단을 제외한 첫풀이 본문은 '+format(len(first_body),',')+'종입니다. 근거 글자가 달라 전문이 달라지는 것과 해석 자체가 달라지는 것을 구분한 수치입니다.</p><table><tr><th>고민 주제</th><th>서로 다른 사주</th><th>답변 후 무료 핵심 문구 수</th><th>동일 문구 최대 인원</th></tr>'
for k,v in analysis['topics'].items():add+=f'<tr><td>{escape(k)}</td><td>{v["count"]:,}</td><td>{v["selected_unique"]}</td><td>{v["selected_largest_group"]}</td></tr>'
add+='</table><h2>글 분량에서 확인한 차이</h2><p>첫풀이 3장 전문의 중앙값은 '+str(result['lengths']['first_chars']['p50'])+'자, 답변 전 무료 핵심풀이 전문은 '+str(result['lengths']['initial_chars']['p50'])+'자, 상황·이유를 고른 뒤 무료 핵심풀이 본문은 '+str(result['lengths']['selected_chars']['p50'])+'자입니다. 제목과 접힌 전문을 포함한 서버 생성 문구 길이이며 화면에서 실제로 읽는 분량이나 시간은 아닙니다. 따라서 길이만으로 이탈률을 계산하지 않았습니다.</p>'
add+='<h2>운영 로그에서 관찰된 별도 지표</h2><p>최근 30일, 첫풀이 화면에 도착한 익명 브라우저 '+str(observed['mature_first'])+'개 중 7일 안에 무료 상세 화면에 도착한 브라우저는 '+str(observed['mature_free_after_first'])+'개입니다. 미도달 비율은 '+str(observed['mature_nonarrival_percent'])+'%입니다. 이는 읽기 완료 이탈률이 아니며, 사람 수나 최신 개선본의 효과를 뜻하지 않습니다. QA 표시 브라우저는 제외했지만 표시되지 않은 시험 방문과 과거 버전이 섞였을 수 있습니다. 현재 운영 첫풀이 버전은 '+escape(observed['production_first_version'])+'이고, 이번 생성 실험은 배포 전 v26입니다. 이 자료로 위 통과 확률을 학습하지 않았습니다.</p><p><strong>결론: 사주 1만 개는 전부 달랐으나, 개인화 핵심 문구의 종류는 제한적입니다. 이 문제의 이탈 영향은 실제 사용자 실험이 필요합니다.</strong></p>'
p=out/'report.html';p.write_text(p.read_text(encoding='utf-8')+add,encoding='utf-8')
files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file() and (p.suffix in ('.gz','.csv','.html') or p.name in ('population.json','results.json','run.json','analysis.json'))}
(out/'artifact-checksums.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
print(json.dumps(analysis,ensure_ascii=True))
