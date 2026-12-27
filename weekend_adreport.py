"""用 ym:ad（广告报表口径）看 12-11 / 12-12 的 Direct 转化，和界面口径对齐。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

GOALS = {
    681410120: 'wpform_submission', 681410312: 'wpform_submit', 681410336: 'tel_click',
    681410285: 'email_click', 681410371: 'chat', 307786483: 'auto_contacts',
    321590895: 'contact_page',
}
params = {
    'ids': '45633777',
    'date1': '2026-12-11',
    'date2': '2026-12-12',
    'dimensions': 'ym:ad:date,ym:ad:directOrder',
    'metrics': 'ym:ad:clicks,ym:ad:visits,' + ','.join('ym:ad:goal%dvisits' % g for g in GOALS),
    'attribution': 'AUTOMATIC',
    'direct_client_logins': 'lisungroup2017',
    'limit': 200,
}
url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
data = json.load(urllib.request.urlopen(req, timeout=60))
print('totals', data['totals'])
for row in data['data']:
    dims = [d.get('name') for d in row['dimensions']]
    vals = row['metrics']
    hits = {GOALS[g]: int(v) for g, v in zip(GOALS, vals[2:]) if v}
    print(dims, 'clicks=%d visits=%d' % (vals[0], vals[1]), hits)
