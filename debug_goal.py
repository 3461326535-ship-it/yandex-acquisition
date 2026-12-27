import json
import sys
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
GID = 681410336

body_obj = {'goal': {'is_favorite': 1}}
body = json.dumps(body_obj).encode('utf-8')
print('body repr:', repr(body))
print('body len:', len(body))

url = 'https://api-metrika.yandex.net/management/v1/counter/%s/goal/%s' % (COUNTER, GID)
req = urllib.request.Request(url, data=body, method='PUT',
                             headers={'Authorization': 'OAuth ' + TOKEN,
                                      'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print('OK', r.status)
        print(r.read().decode('utf-8')[:500])
except urllib.error.HTTPError as e:
    print('HTTP', e.code)
    print(e.read().decode('utf-8', 'replace')[:500])
