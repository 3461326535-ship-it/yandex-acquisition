"""按广告系列统计 Metrica 目标（近 7 天），用于核对 Direct 转化口径。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

GOALS = {
    681410120: 'wpform_submission',
    681410312: 'wpform_submission_submit',
    681410336: 'tel_click',
    681410371: 'chat_online',
    307786483: 'авто: контакты',
    321590895: 'свяжитесь-с-нами(стр)',
}

metrics = ['ym:ad:clicks', 'ym:ad:visits'] + ['ym:ad:goal%dvisits' % g for g in GOALS]
params = {
    'ids': '45633777',
    'date1': '2026-12-04',
    'date2': '2026-12-10',
    'dimensions': 'ym:ad:directOrder',
    'metrics': ','.join(metrics),
    'attribution': 'AUTOMATIC',
    'direct_client_logins': 'lisungroup2017',
    'limit': 100,
}
url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
data = json.load(urllib.request.urlopen(req, timeout=60))

names = list(GOALS.values())
print('series | clicks | visits | ' + ' | '.join(names))
for row in data['data']:
    dim = row['dimensions'][0]
    label = dim.get('name') or '(не определено)'
    vals = row['metrics']
    goals = vals[2:]
    print('%s | %d | %d | %s' % (label, vals[0], vals[1], ' | '.join(str(int(v)) for v in goals)))
print('totals:', data['totals'])
