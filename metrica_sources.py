import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

# 关键目标
GOALS = {
    307786483: 'Автоцель:填联系方式',
    681410120: 'wpform_submission',
    681410312: 'wpform_submission_submit',
    681410336: 'tel_click',
    681410285: 'email_click',
    681410371: 'chat_online',
    322126957: 'Контактная форма',
    230265219: 'Все номера телефонов',
}


def metrica(path, params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


# 按广告来源(ym:s:lastDirectClickOrderName 或 ym:s:lastSignTrafficSource)拆分
# 先看流量来源构成
params = {
    'ids': COUNTER,
    'date1': '2026-11-26',
    'date2': '2026-12-02',
    'metrics': 'ym:s:visits,ym:s:users',
    'dimensions': 'ym:s:lastSignTrafficSource',
    'limit': 20,
}
try:
    d = metrica('', params)
    out = ['=== 流量来源构成（11-26 ~ 12-02）===']
    total = d.get('totals', [0, 0])
    out.append('总计: %s 会话 / %s 用户' % (total[0], total[1]))
    out.append('%-30s %10s %10s' % ('来源', '会话', '用户'))
    for row in d.get('data', []):
        name = (row['dimensions'][0].get('name') if row.get('dimensions') else '?')
        out.append('%-30s %10s %10s' % (name[:30], row['metrics'][0], row['metrics'][1]))
    open(r'D:\20261126-cis-ads\metrica-sources.txt', 'w', encoding='utf-8').write('\n'.join(out))
    print('sources written')
except Exception as e:
    print('FAIL sources:', type(e).__name__, str(e)[:400])
