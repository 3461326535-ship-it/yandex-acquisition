"""查旧 feed 4039059 关联的系列，以及动态广告系列支持情况。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# 1. 旧 feed 关联的 CampaignIds
st, h, t = cli.post('feeds', {'method': 'get', 'params': {
    'SelectionCriteria': {'Ids': [4039059]},
    'FieldNames': ['Id', 'Name', 'CampaignIds', 'NumberOfItems', 'NumberOfListings', 'Status'],
    'UrlFeedFieldNames': ['Url'],
    'Page': {'Limit': 5, 'Offset': 0},
}})
d = json.loads(t)
out.append('=== 旧 feed 4039059 ===')
out.append(json.dumps((d.get('result') or {}).get('Feeds'), ensure_ascii=False, indent=1))

# 2. 现有系列里有没有引用了这个 feed 的
out.append('')
out.append('=== 全部系列（含 Type）===')
st2, h2, t2 = cli.post('campaigns', {'method': 'get', 'params': {
    'SelectionCriteria': {},
    'FieldNames': ['Id', 'Name', 'Type', 'State', 'Status'],
    'Page': {'Limit': 200, 'Offset': 0},
}})
d2 = json.loads(t2)
for c in (d2.get('result') or {}).get('Campaigns') or []:
    out.append('  %-12s %-34s %-22s %s' % (
        c['Id'], c['Name'][:34], c.get('Type'), c.get('State')))

open(r'D:\20261126-cis-ads\old-feed-info.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out[:40]))
