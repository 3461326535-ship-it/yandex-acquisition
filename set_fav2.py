import json
import sys
import urllib.request
import urllib.error

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

CORE = [
    (681410312, 'wpform_submission_submit'),
    (681410285, 'email_click'),
    (681410371, 'chat_online'),
    (307786483, 'Автоцель: заполнил контактные данные'),
]

lines = []
for gid, name in CORE:
    base = 'https://api-metrika.yandex.net/management/v1/counter/%s/goal/%s' % (COUNTER, gid)
    try:
        req = urllib.request.Request(base, headers={'Authorization': 'OAuth ' + TOKEN})
        with urllib.request.urlopen(req, timeout=30) as r:
            cur = json.loads(r.read().decode('utf-8'))['goal']

        if cur.get('is_favorite') == 1:
            lines.append('%-10s %-40s ALREADY 1' % (gid, name))
            continue

        cur.pop('id', None)
        cur['is_favorite'] = 1
        body = json.dumps({'goal': cur}).encode('utf-8')
        req2 = urllib.request.Request(base, data=body, method='PUT',
                                      headers={'Authorization': 'OAuth ' + TOKEN,
                                               'Content-Type': 'application/json'})
        with urllib.request.urlopen(req2, timeout=30) as r:
            g = json.loads(r.read().decode('utf-8'))['goal']
        lines.append('%-10s %-40s is_favorite=%s' % (gid, name, g.get('is_favorite')))
    except urllib.error.HTTPError as e:
        lines.append('%-10s %-40s FAIL %s %s' % (gid, name, e.code,
                                                 e.read().decode('utf-8', 'replace')[:180]))
    except Exception as e:
        lines.append('%-10s %-40s EXC %s' % (gid, name, str(e)[:120]))

open(r'D:\20261126-cis-ads\metrica-fav2.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('done')
