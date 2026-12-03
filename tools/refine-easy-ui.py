"""Direct edits to authored UI paragraphs and calculated-value labels."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def edit(path,changes):
    p=ROOT/path;s=p.read_text(encoding='utf-8')
    for a,b in changes:
        if a not in s:raise ValueError(f'missing source in {path}: {a[:60]}')
        s=s.replace(a,b)
    p.write_text(s,encoding='utf-8')
edit('apps/web/app/daily/page.tsx',[
 ('입력한 계산한 사주는 그대로 두고, 오늘 자 두 글자만 그 위에 얹는 거예요.','출생 정보와 오늘 날짜를 함께 살펴볼게요.'),
 ('오늘의 두 글자가 입력한 계산한 사주와 합·충·오행에서 어디에 놓이는지 계산해요.','두 날짜의 글자가 서로 같은지, 묶이거나 맞서는 조합인지 계산해요.'),
 ('오늘 날짜의 사주 글자 (그날에 새로 서는 두 글자) 이에요. 날마다 <b>두 글자가 다</b>\n        바뀌고, <b>예순 날</b>만에 같은 짝이 돌아와요. 그 둘이 입력한\n        계산한 사주와 어디서 맞물리는지 봐요.','아래 질문 중 실제 상황에 맞는 내용만 참고해 주세요.'),
 ('오늘 벌써 {s.visits}번째요.','오늘 {s.visits}번째 방문이에요.'),
 ('운은 하루에 여러 번 바뀌지 않아요. 자꾸 들여다본다고 달라질 것도 아니에요.\n            오늘은 그만 보시고, 내일\u00a0와 주세요.','오늘 날짜로 계산한 결과는 다시 열어도 같아요. 잠시 쉬었다가 필요할 때 다시 읽어 주세요.'),
 ('g2 · 이전 답변 다시 보기','이전 답변 다시 보기'),('g3 · 차 한 잔','풀이와 함께 보는 차 이야기'),
 ('여섯 달 전 직접 &quot;그렇다&quot;고 한 문장을 여기 다시 꺼내요.\n        아직 쌓인 것이 없어 비워 두었어요.','이전에 답한 내용이 쌓이면 여기서 다시 볼 수 있어요. 지금은 표시할 기록이 없어요.'),
])
edit('apps/web/app/summary/page.tsx',[
 ('여태 참고 미뤄 둔 것을 오늘 한 번 세어 보셨어요. 이 한 장은 그 셈을 접어 둔 거예요 — 주머니에 넣어 두는 자와 같은 거예요.','이번 고민에서 확인한 조건과 오늘 해볼 일을 모았어요. 필요할 때 다시 읽거나 공유할 수 있어요.'),
 ('고리는 90일이 지나면 스스로 닫혀요. 열쇠를 남기지 않는\n        편지처럼, 시간이 지나면 그냥 없어지는 거예요.','공유 링크는 90일 뒤 만료돼요.'),
 ('{sm.strength} · 흐름 {sm.flow} · 없는 것 {EL_WORD[sm.weak_el]} ·\n          필요한 것 {EL_WORD[sm.yongsin]}','{strengthLabel(sm.strength)} · {flowLabel(sm.flow)}<br />\n          계산 비중이 가장 작은 성분: {EL_WORD[sm.weak_el]} · 균형을 살필 성분: {EL_WORD[sm.yongsin]}'),
 ('근거 · 이 한 장은 <b>4기둥 8글자</b>에서 나온 셈만 접어 둔 거예요 ·\n        생년월일시와 고을은 한 자도 안 담겨요 〔풀이 요약 · 공유 payload〕','계산 범위: <b>{s.hourKnown ? "4기둥 8글자" : "시간을 뺀 3기둥 6글자"}</b>. 공유 카드에는 생년월일시와 출생 도시를 넣지 않아요.'),
 ('import { topicAnswers', 'import { topicAnswers')
])
edit('apps/web/app/s/[token]/SharedView.tsx',[
 ('{d.strength} · 흐름 {d.flow} · 없는 것 {EL_WORD[d.weak_el]}','{strengthLabel(d.strength)} · {flowLabel(d.flow)}<br />계산 비중이 가장 작은 성분: {EL_WORD[d.weak_el]}'),
 ('title="건너오다"','title="공유한 풀이"'),
 ('친구에게 맞는 풀이가 지금도 맞는다는 뜻은 아니에요.','공유한 사람에게 맞는 풀이가 읽는 사람에게도 맞는다는 뜻은 아니에요.'),
])
for path in ['apps/web/app/summary/page.tsx','apps/web/app/s/[token]/SharedView.tsx']:
    p=ROOT/path;s=p.read_text(encoding='utf-8');s=s.replace('import Shell from','import { strengthLabel, flowLabel } from "@/lib/reading-labels";\nimport Shell from');p.write_text(s,encoding='utf-8')
p=ROOT/'apps/web/app/report/[id]/page.tsx';s=p.read_text(encoding='utf-8')
s=re.sub(r'<p className="sm">지나온 열 해마다.*?</p>','<p className="sm">출생 정보로 나눈 <b>10년 단위 구간</b>이에요. 각 구간의 글자와 해석을 비교할 수 있어요. 실제로 겪은 일은 이 표만으로 알 수 없어요.</p>',s)
s=re.sub(r'<p className="sm">직접 여기까지 읽었어요\..*?</p>','<p className="sm">풀이 중 실제 상황과 맞았던 점이나 달랐던 점을 남길 수 있어요. 후기를 쓰지 않아도 풀이를 계속 볼 수 있어요.</p>',s)
p.write_text(s,encoding='utf-8')
