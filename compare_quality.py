"""对比 Yandex Direct 与 Google Ads 的落地页、跳出率、停留时长、页深。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
YD = "ym:s:lastDirectClickOrderName!=''"
GA = "ym:s:lastAdvEngine=='Google Ads'"


def m(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


out = []
MET = 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds,ym:s:pageDepth'

for label, filt in (('Yandex Direct', YD), ('Google Ads', GA)):
    out.append('=== %s 总体质量（11-26 ~ 12-03，7天）===' % label)
    try:
        d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
               'metrics': MET, 'filters': filt, 'limit': 1})
        t = d.get('totals', [0, 0, 0, 0])
        out.append('  会话=%d  跳出率=%.1f%%  平均时长=%d秒  平均页深=%.2f' % (
            int(float(t[0])), float(t[1]), int(float(t[2])), float(t[3])))
    except Exception as e:
        out.append('  ERR %s' % str(e)[:150])
    out.append('')

    # 落地页
    out.append('  --- 落地页 TOP10 ---')
    try:
        d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
               'metrics': MET, 'dimensions': 'ym:s:startURLPath',
               'filters': filt, 'sort': '-ym:s:visits', 'limit': 10})
        out.append('  %-52s %6s %8s %7s %6s' % ('落地页', '会话', '跳出%', '时长s', '页深'))
        for row in d.get('data', []):
            p = row['dimensions'][0].get('name', '')
            v = row['metrics']
            out.append('  %-52s %6d %8.1f %7d %6.2f' % (
                p[:52], int(float(v[0])), float(v[1]), int(float(v[2])), float(v[3])))
    except Exception as e:
        out.append('  ERR %s' % str(e)[:150])
    out.append('')

open(r'D:\20261126-cis-ads\quality-compare.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
