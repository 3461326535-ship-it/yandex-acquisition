"""12-11~12-15 ym:ad 目标明细 + 质量。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

GOALS = {
    681410120: 'wpform_submission', 681410312: 'wpform_submit', 681410336: 'tel_click',
    681410285: 'email_click', 681410371: 'chat', 307786483: 'auto_contacts',
    321590895: 'contact_page', 322126957: 'form_btn', 338957614: 'auto_sent',
}

params = {
    'ids': '45633777', 'date1': '2026-12-11', 'date2': '2026-12-15',
    'dimensions': 'ym:ad:date,ym:ad:directOrder',
    'metrics': 'ym:ad:clicks,ym:ad:visits,' + ','.join('ym:ad:goal%dvisits' % g for g in GOALS),
    'attribution': 'AUTOMATIC', 'direct_client_logins': 'lisungroup2017', 'limit': 500,
}
url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
data = json.load(urllib.request.urlopen(req, timeout=60))
for row in data['data']:
    dims = [d.get('name') for d in row['dimensions']]
    vals = row['metrics']
    hits = {GOALS[g]: int(v) for g, v in zip(GOALS, vals[2:]) if v}
    if hits or any(vals[:2]):
        print(dims, 'clicks=%d visits=%d' % (vals[0], vals[1]), hits)
