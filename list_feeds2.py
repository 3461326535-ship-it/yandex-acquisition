"""1) 用 Ids 查 feed；2) 查动态广告的官方 API 支持情况。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# 1. feeds: SelectionCriteria 需要 Ids → 用空 Ids 列表试探 / 或改用 AgencyClients 方式
out.append('=' * 80)
out.append('1. Feed 列表（带 Ids）')
out.append('=' * 80)
for ids in ([], [1]):
    try:
        st, h, t = cli.post('feeds', {'method': 'get', 'params': {
            'SelectionCriteria': {'Ids': ids},
            'FieldNames': ['Id', 'Name', 'Type', 'Status'],
            'Page': {'Limit': 50, 'Offset': 0}}})
        out.append('Ids=%s → HTTP %s %s' % (ids, st, t[:400]))
    except Exception as e:
        out.append('Ids=%s EXC %s' % (ids, str(e)[:150]))

# 2. 动态广告在 v5 中的现状：查 Campaigns 支持的 Type
out.append('')
out.append('=' * 80)
out.append('2. Campaigns 支持的 Type（试探动态广告类型）')
out.append('=' * 80)
for ctype in ('DYNAMIC_TEXT_CAMPAIGN', 'TEXT_CAMPAIGN', 'PRODUCT_CAMPAIGN'):
    try:
        st, h, t = cli.post('campaigns', {'method': 'get', 'params': {
            'SelectionCriteria': {'Types': [ctype]},
            'FieldNames': ['Id', 'Name', 'Type'],
            'Page': {'Limit': 5, 'Offset': 0}}})
        d = json.loads(t)
        if d.get('error'):
            out.append('  %-24s HTTP %s ERR %s' % (ctype, st, d['error'].get('error_string', '')[:80]))
        else:
            cnt = len((d.get('result') or {}).get('Campaigns') or [])
            out.append('  %-24s HTTP %s 数量=%d' % (ctype, st, cnt))
    except Exception as e:
        out.append('  %-24s EXC %s' % (ctype, str(e)[:80]))

open(r'D:\20261126-cis-ads\feed-list2.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
