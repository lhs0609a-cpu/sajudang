"""Measure the unchanged production editorial rubric and retain each result."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'services/api'))
from engine import screenscan,worth

parser=argparse.ArgumentParser()
parser.add_argument('--label',required=True)
args=parser.parse_args()
out=Path(os.environ['LOCALAPPDATA'])/'sajudang-editorial95-20261001'
out.mkdir(exist_ok=True)
screenscan._screens.cache_clear();worth.clear()
rows=screenscan.scan_all()
value=worth.score()
data={'at':datetime.now(timezone.utc).isoformat(),'screens':rows,'worth':value,
      'rubrics':{n:hashlib.sha256((ROOT/'services/api/engine'/n).read_bytes()).hexdigest() for n in ('dramaturgy.py','worth.py')},
      'pages_met':all(r['total']>=95 for r in rows), 'worth_met':value['total']>=95,
      'all_met':all(r['total']>=95 for r in rows) and value['total']>=95}
(out/(args.label+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'worth':value['total'],'axes':{r['key']:r['score'] for r in value['axes']},
 'screens':{r['id']:r['total'] for r in rows},'below':[{'id':r['id'],'score':r['total'],'missing':r['missing']} for r in rows if r['total']<95]},ensure_ascii=False))
