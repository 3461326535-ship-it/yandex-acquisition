import json
import sys
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

url = 'https://api-metrika.yandex.net/management/v1/counter/%s/goals' % COUNTER
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
with urllib.request.urlopen(req, timeout=30) as r:
    d = json.loads(r.read().decode('utf-8'))

goals = d.get('goals', [])
out = []
out.append('=== Metrica 目标完整属性 ===')
out.append('共 %d 个目标' % len(goals))
out.append('')
for g in goals:
    out.append('ID: %s' % g.get('id'))
    out.append('  name: %s' % g.get('name'))
    out.append('  type: %s' % g.get('type'))
    out.append('  is_favorite(关键目标): %s' % g.get('is_favorite'))
    out.append('  default_price: %s' % g.get('default_price'))
    out.append('  flag: %s' % g.get('flag'))
    out.append('  status: %s' % g.get('status'))
    out.append('')

open(r'D:\20261126-cis-ads\metrica-goals-full.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written', len(goals))
