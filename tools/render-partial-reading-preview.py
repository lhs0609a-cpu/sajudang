"""Export the actual server teaser markup for a local design review."""
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'services/api'))
from engine.calendar import build_chart
from engine.features import build_features
from engine.rule_reading import RuleContext
from engine.concern_reading import present_hook_segments

out = ROOT / 'output/partial-reading-preview-20261006'
out.mkdir(parents=True, exist_ok=True)
features = build_features(build_chart(1993, 11, 25, None, None, 'F', False), as_of=date(2026, 10, 6))
context = RuleContext(features, 'pungun', 'money', {'choice': 'pay', 'choice3': 'keep'})
cards = present_hook_segments(context, [])
css = (ROOT / 'apps/web/styles/plain-reading.css').read_text(encoding='utf-8')
body = ''.join('<section class="first-reading-preview-card"><p class="conversion-kicker">' + row['label'] + '</p>' + row['html'] + '</section>' for row in cards)
html = '''<!doctype html><html lang="ko"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>성신당 · 첫 풀이 미리보기</title><style>''' + css + '''
body{margin:0;background:#151c17;color:#eee8d8;font:18px/1.8 "Malgun Gothic",sans-serif;padding:32px 18px}
*{box-sizing:border-box}.conversion-kicker{font-size:13px;color:#d5bd80}
h1{font-size:32px;line-height:1.5}.btn{background:#e6cc91;color:#201e15;padding:14px;border-radius:9px;font-weight:bold;text-decoration:none}
.entry-footnote{font-size:13px;color:#bab9ab}
</style><main class="first-reading-preview">
<p class="conversion-kicker">내 사주에서 먼저 보이는 것</p>
<h1>내가 풀리는 방식,<br>여기서 갈립니다.</h1>
<p>먼저 드러난 흐름을 읽어보세요. 가려 둔 결정적 조건과 그 이유는 무료로 이어서 볼 수 있어요.</p>
''' + body + '''<a class="btn" href="#sample">내 흐름을 바꾸는 조건 · 무료로 보기</a>
<p id="sample" class="entry-footnote">디자인 확인용 샘플 · 실제 서비스 연결 버튼은 앱에서 작동합니다.</p></main></html>'''
(out / 'preview.html').write_text(html, encoding='utf-8')
print(out)
