"""Check the real candidate UI against an isolated API from its frozen source."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=(root/'tools/check-reading-value-app.cjs').read_text(encoding='utf-8')
s=s.replace("const origin='http://127.0.0.1:3046'", "const origin='https://sajudang-fxeiwqcvu-fewfs-projects-83cc0821.vercel.app'")
s=s.replace("FREE_REVIEW_PORT:'8056'", "FREE_REVIEW_PORT:'8056',FREE_REVIEW_ROOT:path.join(process.env.LOCALAPPDATA,'sajudang-reading-value-20261006')")
start=s.index('   const req=m.params.request')
end=s.index('  const run=',start)
s=s[:start]+'''   const req=m.params.request,u=new URL(req.url);
   try {
    if(u.origin===origin && u.pathname.startsWith('/api/backend/')) {
     const r=await fetch(api+u.pathname.replace('/api/backend','')+u.search,{method:req.method,headers:{'Content-Type':'application/json'},body:['GET','HEAD'].includes(req.method)?undefined:req.postData});
     await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:r.status,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(await r.arrayBuffer()).toString('base64')});
    } else if(u.origin===origin && u.pathname==='/api/sales-status') {
     await send('Fetch.fulfillRequest',{requestId:m.params.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'application/json'}],body:Buffer.from(JSON.stringify({ready:false,reason:'gateway_setup'})).toString('base64')});
    } else {await send('Fetch.continueRequest',{requestId:m.params.requestId});}
   } catch(error) {if(error?.code!==-32602)errors.push(String(error));}
  };
'''+s[end:]
s=s.replace('compiled app + isolated synthetic API; payments disabled','real candidate UI + frozen source isolated synthetic API; payments disabled')
(root/'tools/check-reading-value-candidate.cjs').write_text(s,encoding='utf-8')
print('Candidate browser check prepared.')
