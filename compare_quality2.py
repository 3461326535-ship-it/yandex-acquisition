"""修正筛选语法，取 Google Ads 与 Yandex 的完整质量对比。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'


def m(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


out = []
# 先看有哪些 adv engine 值
d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
       'metrics': 'ym:s:visits', 'dimensions': 'ym:s:lastAdvEngine', 'limit': 20})
out.append('=== lastAdvEngine 取值 ===')
for row in d.get('data', []):
    out.append('  %-30s %d' % (row['dimensions'][0].get('name', '?'), int(float(row['metrics'][0]))))
out.append('')

for label, filt in (
    ('Yandex Direct', "ym:s:lastDirectClickOrderName!=''"),
    ('Google Ads', "ym:s:lastAdvEngine=='google_ads'"),
    ('Google Ads(备用)', "ym:s:lastSignAdvEngine=='google_ads'"),
):
    out.append('=== %s ===' % label)
    try:
        d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
               'metrics': 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds,ym:s:pageDepth',
               'filters': filt, 'limit': 1})
        t = d.get('totals', [0, 0, 0, 0])
        out.append('  会话=%d 跳出=%.1f%% 时长=%ds 页深=%.2f' % (
            int(float(t[0])), float(t[1]), int(float(t[2])), float(t[3])))
    except Exception as e:
        out.append('  ERR %s' % str(e)[:120])
    out.append('')

open(r'D:\20261126-cis-ads\quality2.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
