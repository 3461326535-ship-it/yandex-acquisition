"""检查关键目标标记后（12-02 之后）Direct 归因转化是否出现。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
DIRECT = "ym:s:lastDirectClickOrderName!=''"
KEY = {681410336: 'tel_click', 681410312: 'wpform_submit', 681410285: 'email_click',
       681410371: 'chat_online', 307786483: 'fill_contact'}


def m(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


out = []
mv = 'ym:s:visits,' + ','.join('ym:s:goal%sreaches' % g for g in KEY)

# 关键目标标记时间：12-02 约 10:00 北京时间
out.append('=== Direct 归因：每日会话与关键目标转化 ===')
d = m({'ids': COUNTER, 'date1': '2026-11-30', 'date2': '2026-12-03',
       'metrics': mv, 'dimensions': 'ym:s:date', 'filters': DIRECT,
       'sort': 'ym:s:date', 'limit': 50})
for row in d.get('data', []):
    dt = row['dimensions'][0].get('name')
    v = row['metrics']
    out.append('%-12s 会话=%-4d %s  合计=%d' % (
        dt, int(float(v[0])),
        ' '.join('%s=%d' % (nm, int(float(v[i + 1]))) for i, nm in enumerate(KEY.values())),
        sum(int(float(x)) for x in v[1:])))

out.append('')
out.append('=== 对比：广告流量合计（含Google） ===')
d2 = m({'ids': COUNTER, 'date1': '2026-11-30', 'date2': '2026-12-03',
        'metrics': mv, 'dimensions': 'ym:s:date',
        'filters': "ym:s:lastTrafficSource=='ad'", 'sort': 'ym:s:date', 'limit': 50})
for row in d2.get('data', []):
    dt = row['dimensions'][0].get('name')
    v = row['metrics']
    out.append('%-12s 会话=%-4d 转化合计=%d' % (dt, int(float(v[0])),
                                            sum(int(float(x)) for x in v[1:])))

out.append('')
out.append('=== Direct 会话按系列（11-16~12-03） ===')
d3 = m({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-03',
        'metrics': mv, 'dimensions': 'ym:s:lastDirectClickOrderName',
        'filters': DIRECT, 'limit': 30})
for row in d3.get('data', []):
    nm = row['dimensions'][0].get('name', '')
    v = row['metrics']
    out.append('%-34s 会话=%-4d 转化=%d' % (nm[:34], int(float(v[0])),
                                        sum(int(float(x)) for x in v[1:])))

open(r'D:\20261126-cis-ads\goal-check-1203.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
