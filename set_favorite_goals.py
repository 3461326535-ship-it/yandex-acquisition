import json
import sys
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

CORE = [
    (681410336, 'tel_click'),
    (681410312, 'wpform_submission_submit'),
    (681410285, 'email_click'),
    (681410371, 'chat_online'),
    (307786483, 'Автоцель: заполнил контактные данные'),
]

lines = []
for gid, name in CORE:
    url = 'https://api-metrika.yandex.net/management/v1/counter/%s/goal/%s' % (COUNTER, gid)
    body = json.dumps({'goal': {'is_favorite': 1}}).encode('utf-8')
    req = urllib.request.Request(
        url, data=body, method='PUT',
        headers={'Authorization': 'OAuth ' + TOKEN,
                 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read().decode('utf-8'))
        g = d.get('goal', {})
        lines.append('%-10s %-34s is_favorite=%s' % (gid, name, g.get('is_favorite')))
    except urllib.error.HTTPError as e:
        body_err = e.read().decode('utf-8', 'replace')[:300]
        lines.append('%-10s %-34s FAIL %s %s' % (gid, name, e.code, body_err))
    except Exception as e:
        lines.append('%-10s %-34s EXC %s' % (gid, name, str(e)[:120]))

open(r'D:\20261126-cis-ads\metrica-fav-result.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('done')
