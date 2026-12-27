"""确认 feed 字段结构与动态广告系列类型。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# feed 用正确字段名查
out.append('=' * 84)
out.append('1. Feed 列表（正确字段）')
out.append('=' * 84)
try:
    st, h, t = cli.post('feeds', {'method': 'get', 'params': {
        'SelectionCriteria': {'Ids': [1]},
        'FieldNames': ['Id', 'Name', 'BusinessType', 'SourceType', 'Status',
                       'NumberOfItems', 'CampaignIds', 'UpdatedAt'],
        'Page': {'Limit': 50, 'Offset': 0}}})
    d = json.loads(t)
    out.append('HTTP %s' % st)
    if d.get('error'):
        out.append('ERR %s' % json.dumps(d['error'], ensure_ascii=False)[:400])
    else:
        items = (d.get('result') or {}).get('Feeds') or []
        out.append('feed 数量: %d' % len(items))
        for f in items:
            out.append('  %s' % json.dumps(f, ensure_ascii=False))
except Exception as e:
    out.append('EXC %s' % str(e)[:200])

# 动态广告系列的 Type 枚举
out.append('')
out.append('=' * 84)
out.append('2. 试探更多动态广告 Type')
out.append('=' * 84)
for ctype in ('DYNAMIC_TEXT_CAMPAIGN', 'DYNAMIC_BANNER_CAMPAIGN', 'SMART_CAMPAIGN',
              'UNIFIED_CAMPAIGN', 'CONTENT_CAMPAIGN', 'MOBILE_APP_CAMPAIGN'):
    try:
        st, h, t = cli.post('campaigns', {'method': 'get', 'params': {
            'SelectionCriteria': {'Types': [ctype]},
            'FieldNames': ['Id', 'Name', 'Type'],
            'Page': {'Limit': 3, 'Offset': 0}}})
        d = json.loads(t)
        if d.get('error'):
            out.append('  %-26s ERR %s' % (ctype, d['error'].get('error_string', '')[:70]))
        else:
            cnt = len((d.get('result') or {}).get('Campaigns') or [])
            out.append('  %-26s 支持，当前数量=%d' % (ctype, cnt))
    except Exception as e:
        out.append('  %-26s EXC %s' % (ctype, str(e)[:70]))

open(r'D:\20261126-cis-ads\feed-list3.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
