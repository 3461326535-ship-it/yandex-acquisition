"""用正确的 Direct 归因筛选重算：ym:s:lastDirectClickOrderName != ''（仅 Yandex Direct）。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
KEY = {681410336: 'tel_click', 681410312: 'wpform_submit', 681410285: 'email_click',
       681410371: 'chat_online', 307786483: 'fill_contact'}
DIRECT_FILTER = "ym:s:lastDirectClickOrderName!=''"


def metrica(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


out = []
# 1. 每日 Direct 会话 + 转化
metrics = 'ym:s:visits,' + ','.join('ym:s:goal%sreaches' % g for g in KEY)
d = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
             'metrics': metrics, 'dimensions': 'ym:s:date',
             'filters': DIRECT_FILTER, 'sort': 'ym:s:date', 'limit': 100})
out.append('=== 每日（仅 Yandex Direct 归因）===')
out.append('date,visits,' + ','.join(KEY.values()) + ',conv_total')
daily = {}
for row in d.get('data', []):
    dt = row['dimensions'][0].get('name')
    v = row['metrics']
    visits = int(float(v[0]))
    convs = [int(float(x)) for x in v[1:]]
    daily[dt] = {'visits': visits, 'conv': convs, 'total': sum(convs)}
    out.append('%s,%d,%s,%d' % (dt, visits, ','.join(str(c) for c in convs), sum(convs)))

out.append('')
out.append('=== 汇总 ===')
tv = sum(x['visits'] for x in daily.values())
tc = sum(x['total'] for x in daily.values())
out.append('Direct会话合计: %d' % tv)
out.append('Direct转化互合计: %d' % tc)
for i, nm in enumerate(KEY.values()):
    out.append('  %-14s %d' % (nm, sum(x['conv'][i] for x in daily.values())))

open(r'D:\20261126-cis-ads\direct-daily.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
