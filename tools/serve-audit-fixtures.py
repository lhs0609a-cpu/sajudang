"""Loopback-only synthetic API for auditing signed-in and paid UI without charging."""
import os,sys,json,uuid
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
for key in ['REDIS_URL','STORE_PATH','DATABASE_URL','TOSS_SECRET_KEY','TOSS_BILLING_SECRET_KEY']:
    os.environ[key]=''
os.environ['FUNNEL_KEY']='local-audit-only'
sys.path.insert(0,str(ROOT/'services/api'))
from fastapi.testclient import TestClient
from main import app
import store
client=TestClient(app)
birth=dict(year=1993,month=11,day=25,hour=None,minute=None,sex='F',hour_known=False,birth_city='서울')
chart=client.post('/v1/chart',json=birth).json()
sid=str(uuid.uuid4())
account=client.post('/v1/account/signup',json={'username':'audit_'+uuid.uuid4().hex[:12],'password':'synthetic-audit-only-235!','session_id':sid,'consent':True}).json()
token=account['access_token']; headers={'Authorization':'Bearer '+token}
orders=['audit-reading','audit-products']
store.set_json('orders:'+sid,orders)
store.set_json('order:'+orders[0],{'order_id':orders[0],'session_id':sid,'status':'paid','tier':'all','lens_id':'pungun','amount':19900})
store.set_json('order:'+orders[1],{'order_id':orders[1],'session_id':sid,'status':'paid','product_id':'all_bundle','amount':29900})
saved=client.post('/v1/account/save',headers=headers,json={'birth':birth,'lens_id':'pungun','concern':'real_estate','tier':'all','name':'합성 검증'}).json()
share=client.post('/v1/share',json={'chart_id':chart['chart_id'],'lens_id':'pungun','concern':'real_estate','reveal':'full'}).json()
out=ROOT/os.environ.get('SJD_AUDIT_OUT','output/full-audit-20261001');out.mkdir(parents=True,exist_ok=True)
manifest={'chart':chart,'birth':birth,'user':account['user'],'saved_id':saved['id'],'share_token':share['token'],'synthetic':True,'actual_charge':False}
(out/'fixture-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf-8')
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        path=req['path'];h=dict(headers)
        if path.startswith('/v1/admin') or path.startswith('/v1/funnel') or path.startswith('/v1/quality'):
            h['x-funnel-key']='local-audit-only'
        # Financial provider endpoints are intentionally unavailable even locally.
        if any(x in path for x in ['/pay/prepare','/pay/confirm','/pay/refund','/pay/sub/']):
            payload={'status':403,'body':{'detail':'Financial mutation blocked by audit fixture server'}}
        else:
            r=client.request(req.get('method','GET'),path,json=req.get('body'),headers=h)
            try:body=r.json()
            except ValueError:body={'html':r.text}
            payload={'status':r.status_code,'body':body}
        data=json.dumps(payload,ensure_ascii=False).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data)
port=int(os.environ.get('SJD_FIXTURE_PORT','8678'))
print(f'Synthetic audit API ready on 127.0.0.1:{port}',flush=True)
class AuditServer(ThreadingHTTPServer):
    request_queue_size=128
AuditServer(('127.0.0.1',port),Handler).serve_forever()
