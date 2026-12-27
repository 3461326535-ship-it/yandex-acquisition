"""比较不同归因模型下，12-11 / 12-12 Yandex Direct 的目标达成。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

GOALS = {
    681410120: 'wpform', 681410312: 'wpform_submit', 681410336: 'tel',
    681410285: 'email', 681410371: 'chat', 307786483: 'auto_contacts',
    321590895: 'contact_page', 322126957: 'form_btn', 338957614: 'auto_sent',
}
metrics = [f'ym:s:goal{g}reaches' for g in GOALS]

for attr in ['LAST', 'LAST_YANDEX_DIRECT_CLICK', 'CROSS_DEVICE_LAST_SIGNIFICANT', 'AUTOMATIC']:
    params = {
        'ids': '45633777', 'date1': '2026-12-11', 'date2': '2026-12-12',
        'dimensions': 'ym:s:date,ym:s:lastAdvEngine',
        'metrics': ','.join(metrics), 'attribution': attr,
        'filters': "ym:s:lastAdvEngine=='ya_direct'", 'limit': 100,
    }
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + cli.resolve_token()})
    try:
        data = json.load(urllib.request.urlopen(req, timeout=60))
        rows = []
        for r in data['data']:
            hits = {GOALS[g]: int(v) for g, v in zip(GOALS, r['metrics']) if v}
            rows.append(([d.get('name') for d in r['dimensions']], hits))
        print(attr, rows)
    except Exception as exc:
        print(attr, type(exc).__name__, exc)
