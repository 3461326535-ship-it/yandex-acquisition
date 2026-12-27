"""用正确语法取 Google Ads 与 Yandex 落地页/质量明细。"""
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
FILTERS = [
    ('Yandex Direct', "ym:s:lastAdvEngine=='Yandex: Direct'"),
    ('Google Ads', "ym:s:lastAdvEngine=='Google Ads'"),
]

for label, filt in FILTERS:
    out.append('===== %s（11-26 ~ 12-03）=====' % label)
    try:
        d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
               'metrics': 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds,ym:s:pageDepth',
               'filters': filt, 'limit': 1})
        t = d.get('totals', [0, 0, 0, 0])
        out.append('汇总: 会话=%d 跳出=%.1f%% 时长=%ds 页深=%.2f' % (
            int(float(t[0])), float(t[1]), int(float(t[2])), float(t[3])))
    except Exception as e:
        out.append('汇总 ERR %s' % str(e)[:120])

    out.append('')
    out.append('落地页 TOP10:')
    try:
        d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
               'metrics': 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds',
               'dimensions': 'ym:s:startURLPath', 'filters': filt,
               'sort': '-ym:s:visits', 'limit': 10})
        out.append('  %-58s %5s %7s %6s' % ('路径', '会话', '跳出%', '时长s'))
        for row in d.get('data', []):
            v = row['metrics']
            out.append('  %-58s %5d %7.1f %6d' % (
                row['dimensions'][0].get('name', '')[:58],
                int(float(v[0])), float(v[1]), int(float(v[2]))))
    except Exception as e:
        out.append('  ERR %s' % str(e)[:120])
    out.append('')

open(r'D:\20261126-cis-ads\quality3.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
