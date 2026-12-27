"""查询实际 feed 列表与动态广告系列支持。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# 1. feeds 列表
out.append('=' * 80)
out.append('1. Feed 列表')
out.append('=' * 80)
try:
    st, h, t = cli.post('feeds', {'method': 'get', 'params': {
        'SelectionCriteria': {},
        'FieldNames': ['Id', 'Name', 'Type', 'Status', 'SourceType', 'Url'],
        'Page': {'Limit': 50, 'Offset': 0}}})
    out.append('HTTP %s' % st)
    d = json.loads(t)
    if d.get('error'):
        out.append('ERR %s' % json.dumps(d['error'], ensure_ascii=False)[:400])
    else:
        items = (d.get('result') or {}).get('Feeds') or []
        out.append('feed 数量: %d' % len(items))
        for f in items:
            out.append('  %s' % json.dumps(f, ensure_ascii=False))
except Exception as e:
    out.append('EXC %s' % str(e)[:200])

# 2. 动态广告相关：查 TEXT_CAMPAIGN 是否支持 DynamicTextAd
out.append('')
out.append('=' * 80)
out.append('2. 动态广告服务探测')
out.append('=' * 80)
for svc in ('dynamictextadtargets', 'textadtargets', 'dynamicads', 'audiencetargets'):
    try:
        st, h, t = cli.post(svc, {'method': 'get', 'params': {
            'SelectionCriteria': {}, 'FieldNames': ['Id'],
            'Page': {'Limit': 3, 'Offset': 0}}})
        if st == 404:
            out.append('  %-24s 404 不存在' % svc)
        else:
            out.append('  %-24s HTTP %s %s' % (svc, st, t[:180]))
    except SystemExit:
        out.append('  %-24s EXIT' % svc)
    except Exception as e:
        out.append('  %-24s EXC %s' % (svc, str(e)[:80]))

open(r'D:\20261126-cis-ads\feed-list.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
