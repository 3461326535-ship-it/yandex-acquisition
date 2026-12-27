import json
import os
import sys
import urllib.request
import urllib.parse

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

# Metrica Statistics API: 按流量来源看会话与转化
metrics = 'ym:s:visits,ym:s:users,ym:s:goal45633777reaches'
# 实际上要找 goal id，先看 goals 列表
url = 'https://api-metrika.yandex.net/management/v1/counter/%s/goals' % COUNTER
req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode('utf-8'))
    goals = d.get('goals', [])
    print('goals:', len(goals))
    for g in goals:
        print('  %-12s %-30s %s' % (g.get('id'), g.get('name')[:30], g.get('type')))
except Exception as e:
    print('METRICA GOALS FAIL:', type(e).__name__, str(e)[:300])
