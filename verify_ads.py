import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

status, headers, text = cli.post('ads', {'method': 'get', 'params': {
    'SelectionCriteria': {'CampaignIds': [716738018, 716738019, 716738020, 716738021]},
    'FieldNames': ['Id', 'AdGroupId', 'CampaignId', 'Status', 'State', 'Type'],
    'TextAdFieldNames': ['Title', 'Title2', 'Text', 'Href', 'DisplayUrlPath', 'SitelinkSetId', 'VCardId'],
    'Page': {'Limit': 100, 'Offset': 0},
}})

d = json.loads(text)
ads = d['result']['Ads']
print('total ads', len(ads))
lines = []
nocopy = 0
for a in ads:
    ta = a.get('TextAd') or {}
    has_sl = bool(ta.get('SitelinkSetId'))
    has_dp = bool(ta.get('DisplayUrlPath'))
    if not (has_sl and has_dp):
        nocopy += 1
    lines.append('%-20s %-12s %s  sl=%-12s dp=%-16s  %s' % (
        a['Id'], a['AdGroupId'], a.get('Status'),
        ta.get('SitelinkSetId'), ta.get('DisplayUrlPath'), (ta.get('Title') or '')[:38]))
print('incomplete:', nocopy)
print('\n'.join(lines))
open(r'D:\20261126-cis-ads\ads-verify.txt', 'w', encoding='utf-8').write('\n'.join(lines))
