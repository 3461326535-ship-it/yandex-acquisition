"""探查 Yandex Direct 账户是否已有 feed，以及是否有动态广告系列。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# 1. 现有系列的类型分布
out.append('=' * 80)
out.append('1. 现有系列类型')
out.append('=' * 80)
status, headers, text = cli.post('campaigns', {'method': 'get', 'params': {
    'SelectionCriteria': {},
    'FieldNames': ['Id', 'Name', 'Type', 'State', 'Status'],
    'Page': {'Limit': 200, 'Offset': 0},
}})
try:
    d = json.loads(text)
    for c in d.get('result', {}).get('Campaigns', []):
        out.append('  %-12s %-36s Type=%-22s %s/%s' % (
            c['Id'], c['Name'][:36], c.get('Type'), c.get('State'), c.get('Status')))
except Exception as e:
    out.append('  ERR %s' % text[:300])

# 2. feed 相关服务探测
out.append('')
out.append('=' * 80)
out.append('2. Feed 服务探测')
out.append('=' * 80)
for svc in ('feeds', 'feeditems', 'adextensions', 'creatives', 'businesses'):
    try:
        st, h, t = cli.post(svc, {'method': 'get', 'params': {
            'SelectionCriteria': {}, 'FieldNames': [], 'Page': {'Limit': 5, 'Offset': 0}}})
        if st == 404:
            out.append('  %-16s HTTP 404 (服务不存在)' % svc)
        else:
            out.append('  %-16s HTTP %s  %s' % (svc, st, t[:200]))
    except SystemExit:
        out.append('  %-16s EXIT (服务不存在)' % svc)
    except Exception as e:
        out.append('  %-16s EXC %s' % (svc, str(e)[:100]))

open(r'D:\20261126-cis-ads\feed-probe.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
