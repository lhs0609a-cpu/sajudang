"""Matched before/after examples from immutable deployed code and current code."""
from pathlib import Path
import os, subprocess, sys, runpy
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/free-value-20261005'
OUT.mkdir(parents=True,exist_ok=True)
BASE=Path(os.environ['LOCALAPPDATA'])/'sajudang-editorial95-20261005-r2'
program=r'''
import sys,json,socket
from pathlib import Path
from datetime import date
from html import escape
sys.path.insert(0,sys.argv[1])
from engine.calendar import build_chart
from engine.features import build_features
from engine.report import build_report
from engine.topic import CONCERNS,ask_spec
from engine.evidence_packet import LENS_AXES
from quality_revision import source_fingerprint
assert source_fingerprint(Path(sys.argv[1]).parents[1])=='50228f8652a484a5d9c154afb6176f917452a048bb17286bc584d7657ad2dd5b'
def no_network(*a,**kw):raise AssertionError('No network calls in deterministic review')
socket.socket.connect=no_network
f=build_features(build_chart(1993,11,25,None,None,'F',False),as_of=date(2026,10,5))
rows=[]
for concern in CONCERNS:
 spec=ask_spec(concern)
 topic={('choice' if n==1 else 'choice'+str(n)):spec['options'+('' if n==1 else str(n))][0]['id'] for n in range(1,4)}
 for lid in LENS_AXES:
  report=build_report(f,'editorial-audit',lid,'free',concern,extras={'topic':topic})
  body=''.join('<h2>'+escape(x['title'])+'</h2>'+x['html'] for x in report['cuts'] if x['id'] in ('spine_depth','spine_scene','lens_bridge','solace','closing_cut'))
  rows.append(dict(lens=lid,concern=concern,html=body))
Path(sys.argv[2]).write_text(json.dumps(dict(label='직전 운영 배포와 출생 정보·기준일·고민·선택 답을 모두 맞춘 비교입니다.',samples=rows),ensure_ascii=False),encoding='utf-8')
'''
subprocess.run([sys.executable,'-X','utf8','-c',program,str(BASE/'services/api'),str(OUT/'before.json')],
    check=True,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
os.environ['READING_REVIEW_OUTPUT']=str(OUT)
runpy.run_path(str(ROOT/'tools/audit-editorial95.py'),run_name='__main__')
