from pathlib import Path
import os
root=Path(__file__).resolve().parents[1]
dst=Path(os.environ['LOCALAPPDATA'])/'sajudang-turning-points-20261007-r1'
s=(root/'tools/check-conversion-experiment.cjs').read_text(encoding='utf-8')
s=s.replace("choice:'pay',choice3:'keep'","choice:'pay'")
s=s.replace("assert.equal(await run(\"document.querySelectorAll('.specific-reading-closeup').length\"),arm);", "assert.equal(await run(\"document.querySelectorAll('.specific-reading-closeup').length\"),arm);\n    assert.ok(await run(\"!!document.querySelector('[data-turning-point]')\"));")
(dst/'tools/check-turning-points.cjs').write_text(s,encoding='utf-8')
