"""12-11~12-13 各系列点击后的访问质量（跳出率、时长）。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

params = {
    'ids': '45633777',
    'date1': '2026-12-11',
    'date2': '2026-12-13',
    'dimensions': 'ym:s:lastDirectClickOrderName',
    'metrics': 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds,ym:s:pageDepth',
    'attribution': 'AUTOMATIC',
    'filters': "ym:s:lastAdvEngine=='ya_direct'",
    'limit': 50,
}
url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
data = json.load(urllib.request.urlopen(req, timeout=60))
for row in data['data']:
    name = row['dimensions'][0].get('name') or '(не определено)'
    visits, bounce, dur, depth = row['metrics']
    print('%-40s visits=%5d bounce=%5.1f%% dur=%6.1fs depth=%.2f' % (name, visits, bounce, dur, depth))
