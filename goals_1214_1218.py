"""12-14~12-18 ym:ad 目标明细。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

GP = {681410120: 'wpform', 681410312: 'submit', 681410336: 'tel', 681410285: 'email',
      681410371: 'chat', 307786483: 'auto_contacts', 321590895: 'contact_page',
      322126957: 'form_btn', 338957614: 'auto_sent'}
params = {
    'ids': '45633777', 'date1': '2026-12-14', 'date2': '2026-12-18',
    'dimensions': 'ym:ad:date,ym:ad:directOrder',
    'metrics': 'ym:ad:clicks,ym:ad:visits,' + ','.join('ym:ad:goal%dvisits' % g for g in GP),
    'attribution': 'AUTOMATIC', 'direct_client_logins': 'lisungroup2017', 'limit': 300,
}
url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
data = json.load(urllib.request.urlopen(req, timeout=60))
for r in data['data']:
    hits = {GP[g]: int(v) for g, v in zip(GP, r['metrics'][2:]) if v}
    if hits:
        print([x.get('name') for x in r['dimensions']], hits)
