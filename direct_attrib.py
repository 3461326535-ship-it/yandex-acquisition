"""验证 Direct 归因：用 yclid 相关维度看广告点击是否能识别到具体系列。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

DIMS = [
    ('ym:s:lastDirectClickOrderName', 'Direct系列名'),
    ('ym:s:lastDirectClickBannerName', 'Direct广告名'),
    ('ym:s:lastDirectClickOrder', 'Direct系列ID'),
    ('ym:s:lastTrafficSource', '最后来源'),
    ('ym:s:lastAdvEngine', '广告系统'),
]

out = []
for dim, label in DIMS:
    try:
        url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode({
            'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-02',
            'metrics': 'ym:s:visits', 'dimensions': dim, 'limit': 15,
        })
        req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read().decode('utf-8'))
        out.append('=== %s (%s) ===' % (label, dim))
        rows = d.get('data', [])
        if not rows:
            out.append('  (空)')
        for row in rows:
            name = row['dimensions'][0].get('name') if row.get('dimensions') else '(null)'
            out.append('  %-40s %s' % (str(name)[:40], row['metrics'][0]))
        out.append('')
    except Exception as e:
        out.append('=== %s === ERR %s %s' % (label, type(e).__name__, str(e)[:200]))
        out.append('')

open(r'D:\20261126-cis-ads\direct-attrib.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
