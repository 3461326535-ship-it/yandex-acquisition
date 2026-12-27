import json
import sys
import urllib.request
import urllib.error

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
GID = 681410336
URL = 'https://api-metrika.yandex.net/management/v1/counter/%s/goal/%s' % (COUNTER, GID)


def attempt(label, body_bytes, ctype, method='PUT'):
    req = urllib.request.Request(URL, data=body_bytes, method=method,
                                 headers={'Authorization': 'OAuth ' + TOKEN,
                                          'Content-Type': ctype})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read().decode('utf-8')
            return '%s -> OK %s %s' % (label, r.status, txt[:200])
    except urllib.error.HTTPError as e:
        return '%s -> HTTP %s %s' % (label, e.code, e.read().decode('utf-8', 'replace')[:220])
    except Exception as e:
        return '%s -> EXC %s' % (label, str(e)[:150])


results = []

# 1 当前写法
results.append(attempt('A {"goal":{"is_favorite":1}}', b'{"goal": {"is_favorite": 1}}', 'application/json'))

# 2 布尔 true
results.append(attempt('B is_favorite:true', b'{"goal":{"is_favorite":true}}', 'application/json'))

# 3 不包 goal
results.append(attempt('C flat is_favorite:1', b'{"is_favorite":1}', 'application/json'))

# 4 带 charset
results.append(attempt('D charset', b'{"goal":{"is_favorite":1}}', 'application/json; charset=utf-8'))

# 5 完整 goal 对象（先读再写）
try:
    req = urllib.request.Request('https://api-metrika.yandex.net/management/v1/counter/%s/goal/%s' % (COUNTER, GID),
                                 headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=30) as r:
        cur = json.loads(r.read().decode('utf-8'))['goal']
    cur.pop('id', None)
    cur['is_favorite'] = 1
    full = json.dumps({'goal': cur}).encode('utf-8')
    results.append(attempt('E full-object', full, 'application/json'))
except Exception as e:
    results.append('E read failed: %s' % str(e)[:150])

open(r'D:\20261126-cis-ads\debug-goal2.txt', 'w', encoding='utf-8').write('\n'.join(results))
print('done')
