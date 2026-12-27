import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'


def metrica(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


d = metrica({'ids': COUNTER, 'date1': '2026-11-24', 'date2': '2026-11-30',
             'metrics': 'ym:s:visits', 'dimensions': 'ym:s:date',
             'filters': "ym:s:lastTrafficSource=='ad'", 'sort': 'ym:s:date', 'limit': 50})
print('=== 广告来源按日会话 ===')
for row in d.get('data', []):
    print(' ', row['dimensions'][0].get('name'), int(float(row['metrics'][0])))

d2 = metrica({'ids': COUNTER, 'date1': '2026-11-24', 'date2': '2026-11-30',
              'metrics': 'ym:s:visits', 'dimensions': 'ym:s:date',
              'filters': "ym:s:lastDirectClickOrderName!=''", 'sort': 'ym:s:date', 'limit': 50})
print('=== Direct点击归因按日会话 ===')
for row in d2.get('data', []):
    print(' ', row['dimensions'][0].get('name'), int(float(row['metrics'][0])))
