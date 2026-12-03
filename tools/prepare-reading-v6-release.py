"""Build v6 on the previously verified release without publishing unrelated edits."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/deploy-reading-journey-v6'
assert not OUT.exists(), 'Release snapshot already exists'
shutil.copytree(ROOT/'output/deploy-reading-journey-v5',OUT,ignore=shutil.ignore_patterns('node_modules','.next','__pycache__','.pytest_cache','var','*.log','*.tsbuildinfo'))
files='''services/api/engine/reading_insight.py
services/api/engine/reading_context.py
services/api/engine/personal_reading.py
services/api/engine/reading_chapters.py
services/api/engine/report.py
services/api/engine/peek.py
services/api/engine/daily.py
services/api/engine/fortune_reading.py
services/api/routers/hook.py
services/api/routers/fortune.py
services/api/routers/daily.py
services/api/schemas/api.py
services/api/fortune_products.py
packages/shared-types/chart.ts
apps/web/lib/reading-journey.ts
apps/web/lib/screen-explanations.ts
apps/web/lib/api.ts
apps/web/components/ReadingGuide.tsx
apps/web/components/NextReading.tsx
apps/web/components/LockedVeil.tsx
apps/web/components/ReadingArtwork.tsx
apps/web/components/Shell.tsx
apps/web/components/FortuneReading.tsx
apps/web/app/lobby/page.tsx
apps/web/app/daily/page.tsx
apps/web/app/fortune/page.tsx
apps/web/app/fortune/result/page.tsx
apps/web/styles/plain-reading.css
tests/test_reading_insight.py
tests/test_reading_context.py'''.splitlines()
for name in files:
    target=OUT/name
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/name,target)

# These working files also contain unrelated, unfinished conversion work.
# Only the reading/copy changes are transferred to the tested v5 baseline.
def replace(name, before, after):
    path=OUT/name
    text=path.read_text(encoding='utf-8')
    assert before in text,(name,before)
    path.write_text(text.replace(before,after,1),encoding='utf-8')
    if name not in files: files.append(name)

replace('apps/web/app/page.tsx','<h1>왜 나는, 비슷한 일에<br/>마음이 걸릴까.</h1>','<h1>더 애써야 할까.<br/>다르게 해야 할까.</h1>')
replace('apps/web/app/page.tsx','돈, 일, 사랑, 사람.<br/>지금 그대가 품은 질문부터 읽겠소.','돈은 벌었는데 내 몫이 남지 않는 일.<br/>마음은 전했는데 같은 말로 서운해지는 관계.<br/>사주와 지금의 상황을 함께 놓고, 어디서 답이 갈리는지 읽겠소.')
replace('apps/web/app/pay/page.tsx','방금 멈춘 질문은 「{readingIntent.title}」이오. 결제하면 그 질문의 원인·갈림길·행동 판정부터 바로 열립니다.','방금 고른 「{readingIntent.title}」부터 이어서 읽을 수 있소. 아래에서 이 항목이 포함된 상품인지 먼저 확인하시오.')
replace('apps/web/app/pay/page.tsx','무료에서 본 결과 뒤에는 왜 반복됐는지, 무엇을 멈출지, 언제 다시 판단할지가 남아 있소.','더 애쓸 일과 방법을 바꿀 일은 다르오. 무료에서 떠오른 질문을 시기·관계·선택 조건으로 나누어 더 자세히 읽어보시오.')
replace('apps/web/components/InlinePaidReading.tsx','const chapterQuestion = CHAPTER_QUESTIONS','const chapterQuestion = cut.reader_question ?? CHAPTER_QUESTIONS')
replace('apps/web/components/InlinePaidReading.tsx',"{PAIN_POINTS[concern]?.[index] ?? CHARACTER_QUESTIONS[lensId]}","{cut.reader_deliverable ?? '무료 풀이에서 더 궁금해진 내용을 이어서 읽는 항목입니다.'}")
replace('apps/web/components/InlinePaidReading.tsx','「{cut.title}」의 원인·분기·행동 판정 ·','「{cut.reader_title ?? cut.title}」 ·')
replace('apps/web/app/report/[id]/page.tsx','guide={rep.editorial} />','guide={rep.editorial} revelation={freeRevelation(rep.cuts)} />')
manifest={'base':'deployed reading-journey-v5','files':[{'path':name,'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest()} for name in files]}
(ROOT/'output/reading-journey-v6/release-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Prepared {len(files)} source files in {OUT}')
