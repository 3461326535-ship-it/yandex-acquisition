"""定位周五 contact_page、周六 email_click 的发生小时（莫斯科时间）。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

CASES = [
    ('2026-12-11', 321590895, 'Свяжитесь с нами (страница /contact-us)'),
    ('2026-12-12', 681410285, 'email_click (клик по почте)'),
]

for day, goal, label in CASES:
    params = {
        'ids': '45633777',
        'date1': day,
        'date2': day,
        'dimensions': 'ym:ad:hour',
        'metrics': 'ym:ad:goal%dvisits' % goal,
        'attribution': 'AUTOMATIC',
        'direct_client_logins': 'lisungroup2017',
        'limit': 50,
    }
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    print(day, label)
    for row in data['data']:
        if row['metrics'][0]:
            print('   ', row['dimensions'][0].get('name'), 'МСК  ->', '北京', '%02d:00' % ((int(row['dimensions'][0]['id']) + 5) % 24))
