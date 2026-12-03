"""Read-only production aggregates; never export browser identifiers."""
import json,shlex,subprocess
from pathlib import Path
code='''import sys,json
sys.path.insert(0,'/app/services/api')
from analytics import _rows
from datetime import datetime,timedelta,timezone
now=datetime.now(timezone.utc);rows=_rows()
qa={r.get('sid') for r in rows if r.get('name')=='visit_context' and r.get('yes')==1}
events=[]
for r in rows:
 if r.get('sid') in qa or not r.get('sid'):continue
 try:at=datetime.fromisoformat(str(r.get('at','')).replace('Z','+00:00'))
 except (TypeError,ValueError):continue
 if at.tzinfo is None:at=at.replace(tzinfo=timezone.utc)
 if now-timedelta(days=30)<=at<=now:events.append((at,r))
events.sort(key=lambda x:x[0]);first={}
for at,r in events:
 if r.get('name')=='screen' and r.get('screen')=='a7':first.setdefault(r['sid'],at)
reached=set()
for at,r in events:
 sid=r['sid']
 if sid in first and first[sid]<=at<=first[sid]+timedelta(days=7) and r.get('name')=='screen' and r.get('screen')=='d0':reached.add(sid)
mature={sid for sid,at in first.items() if at<=now-timedelta(days=7)}
from engine.first_reading_teaser import VERSION
print(json.dumps(dict(checked_at=now.isoformat(),first_screen_browsers=len(first),free_after_first=len(reached),mature_first=len(mature),mature_free_after_first=len(mature&reached),mature_nonarrival_percent=round(100*(len(mature)-len(mature&reached))/len(mature),2) if mature else None,read_completion_measured=False,production_first_version=VERSION,window_days=7,lookback_days=30,unit='anonymous browser',qa_excluded=len(qa),warning='Not unique people; historical releases mixed, unmarked QA may remain; first-screen to free-screen arrival only, not read completion.')))
'''
out=Path('output/distinct-readings-10000-20261016');out.mkdir(parents=True,exist_ok=True)
r=subprocess.run(['fly.exe','ssh','console','--app','sajudang-api','-C','python -c '+shlex.quote(code)],capture_output=True,text=True,encoding='utf-8',timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
result=next(json.loads(x) for x in r.stdout.splitlines() if x.startswith('{'))
(out/'observed-reading-cohort.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result))
