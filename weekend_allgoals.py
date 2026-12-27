"""12-11 / 12-12 全部目标在 Yandex Direct 来源下的达成情况。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

GOALS = {
    307786483: 'Автоцель: заполнил контакты',
    681410285: 'email_click',
    681410312: 'wpform_submission_submit',
    681410336: 'tel_click',
    681410371: 'chat_online',
    321590895: 'Свяжитесь с нами (страница)',
    322126957: 'Контактная форма (кнопка)',
    230265219: 'Все номера телефонов',
    321675597: 'Форма страницы продукта',
    328615827: 'Отправка формы',
    328615871: 'SalesHK email',
    328615872: 'SalesSH email',
    328615873: 'SalesDE email',
    328615874: 'Sales email',
    329102185: 'Автоцель: клик по email',
    338957614: 'Автоцель: отправлены контакты',
    681410120: 'wpform_submission',
}

params = {
    'ids': '45633777',
    'date1': '2026-12-11',
    'date2': '2026-12-12',
    'dimensions': 'ym:s:date,ym:s:lastDirectClickOrder',
    'metrics': ','.join('ym:s:goal%dreaches' % g for g in GOALS),
    'attribution': 'AUTOMATIC',
    'filters': "ym:s:lastAdvEngine=='ya_direct'",
    'limit': 200,
}
url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
data = json.load(urllib.request.urlopen(req, timeout=60))
for row in data['data']:
    dims = [d.get('name') for d in row['dimensions']]
    hits = {GOALS[g]: int(v) for g, v in zip(GOALS, row['metrics']) if v}
    if hits:
        print(dims, hits)
