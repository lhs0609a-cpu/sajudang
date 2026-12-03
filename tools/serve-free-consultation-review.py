"""Run a loopback-only review API with in-memory data and no payment provider."""
import os
import sys
from pathlib import Path

ROOT=Path(os.environ.get('FREE_REVIEW_ROOT',str(Path(__file__).resolve().parents[1])))
for key in ('REDIS_URL','STORE_PATH','DATABASE_URL','TOSS_SECRET_KEY','TOSS_BILLING_SECRET_KEY'):
    os.environ[key]=''
os.environ['CORS_ORIGINS']='http://127.0.0.1:3046,http://localhost:3046'
sys.path.insert(0,str(ROOT/'services/api'))
from main import app
from starlette.responses import JSONResponse

@app.middleware('http')
async def no_payments(request,call_next):
    if any(part in request.url.path for part in ('/pay/prepare','/pay/confirm','/pay/refund','/pay/sub/')):
        return JSONResponse({'detail':'검토 서버에서는 실제 결제를 진행하지 않아요.'},status_code=403)
    return await call_next(request)

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=int(os.environ.get('FREE_REVIEW_PORT','8046')))
