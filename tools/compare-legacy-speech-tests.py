"""Compare unchanged legacy expectations against the live baseline and candidate."""
import json,os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'output/context-quality-20261012'
if len(sys.argv)>1:
 label=sys.argv[1]
 source=root if label=='candidate' else Path(os.environ['LOCALAPPDATA'])/'sajudang-personal-resolution-20261012-r1'
 sys.path.insert(0,str(source/'services/api'))
 import engine
 import pytest
 class Results:
  def __init__(self):self.failed=[];self.passed=[]
  def pytest_runtest_logreport(self,report):
   if report.failed:self.failed.append(report.nodeid)
   elif report.when=='call' and report.passed:self.passed.append(report.nodeid)
 result=Results()
 pytest.main([str(root/'tests/test_character_easy_speech.py'),'-q','--tb=no'],plugins=[result])
 (out/('legacy-'+label+'.json')).write_text(json.dumps(dict(failed=result.failed,passed=result.passed),indent=2),encoding='utf-8')
else:
 for label in ('baseline','candidate'):
  with (out/('legacy-'+label+'.log')).open('w',encoding='utf-8') as log:
   child=subprocess.run([sys.executable,__file__,label],cwd=root,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  assert child.returncode==0,label
 a=json.loads((out/'legacy-baseline.json').read_text());b=json.loads((out/'legacy-candidate.json').read_text())
 result=dict(baseline_failures=len(a['failed']),candidate_failures=len(b['failed']),new_failures=sorted(set(b['failed'])-set(a['failed'])))
 (out/'legacy-comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 assert not result['new_failures'],result
 print(json.dumps(result))
