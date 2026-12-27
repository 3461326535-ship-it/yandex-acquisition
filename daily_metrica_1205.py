"""Read-only Metrica snapshot for delayed Dec 5 reminder."""
import json, sys, urllib.parse, urllib.request
sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli
TOKEN = cli.resolve_token()
BASE = {'ids':'45633777','date1':'2026-12-03','date2':'2026-12-09','accuracy':'full','limit':1000}
GOALS = {'form_submit':681410312,'tel_click':681410336,'email_click':681410285,'chat_online':681410371,'contact_data_auto':307786483}
metrics = 'ym:s:visits,ym:s:bounceRate,' + ','.join('ym:s:goal%sreaches'%x for x in GOALS.values())
queries = {
 'campaign_daily': {'dimensions':'ym:s:date,ym:s:lastDirectClickOrderName','filters':"ym:s:lastDirectClickOrderName!=''"},
 'country': {'dimensions':'ym:s:regionCountry','filters':"ym:s:lastDirectClickOrderName!=''"},
 'source': {'dimensions':'ym:s:lastSignTrafficSource'},
}
out={}
for name, ext in queries.items():
 p=dict(BASE,metrics=metrics,**ext)
 url='https://api-metrika.yandex.net/stat/v1/data?'+urllib.parse.urlencode(p)
 try:
  req=urllib.request.Request(url, headers={'Authorization':'OAuth '+TOKEN})
  with urllib.request.urlopen(req,timeout=90) as r: out[name]=json.load(r)
  print(name,'ok',len(out[name].get('data',[])),file=sys.stderr)
 except Exception as e: out[name]={'error':type(e).__name__+': '+str(e)[:500]}; print(name,'failed',str(e)[:200],file=sys.stderr)
with open('report-1210-metrica.json','w',encoding='utf-8') as f: json.dump({'goalIds':GOALS,'results':out},f,ensure_ascii=False,indent=2)
