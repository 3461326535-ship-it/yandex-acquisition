"""验证 Metrica 里这些转化到底归因给谁：按会话来源拆分关键目标转化。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

# 只看关键目标
KEY_GOALS = {
    681410336: 'tel_click',
    681410312: 'wpform_submit',
    681410285: 'email_click',
    681410371: 'chat_online',
    307786483: '自动-填联系方式',
}


def metrica(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


out = []
out.append('=== 关键目标转化按流量来源拆分（11-26 ~ 12-02）===')

metrics = ','.join('ym:s:goal%sreaches' % g for g in KEY_GOALS)
try:
    d = metrica({
        'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-02',
        'metrics': metrics,
        'dimensions': 'ym:s:lastSignTrafficSource',
        'limit': 30,
    })
    out.append('%-24s %s' % ('来源', ' '.join('%-10s' % n for n in KEY_GOALS.values())))
    for row in d.get('data', []):
        name = row['dimensions'][0].get('name') if row.get('dimensions') else '?'
        vals = ' '.join('%-10s' % v for v in row['metrics'])
        out.append('%-24s %s' % (name[:24], vals))
except Exception as e:
    out.append('ERR: %s %s' % (type(e).__name__, str(e)[:300]))

out.append('')
out.append('=== 按广告系列(Direct)拆分 ===')
try:
    d = metrica({
        'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-02',
        'metrics': metrics,
        'dimensions': 'ym:s:lastDirectClickOrder',
        'limit': 30,
    })
    for row in d.get('data', []):
        name = row['dimensions'][0].get('name') if row.get('dimensions') else '?'
        vals = ' '.join('%-10s' % v for v in row['metrics'])
        out.append('%-34s %s' % (name[:34], vals))
except Exception as e:
    out.append('ERR: %s %s' % (type(e).__name__, str(e)[:300]))

open(r'D:\20261126-cis-ads\keygoal-sources.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
