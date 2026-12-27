import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

status, headers, text = cli.post('ads', {'method': 'get', 'params': {
    'SelectionCriteria': {'CampaignIds': [716738018, 716738019, 716738020, 716738021]},
    'FieldNames': ['Id', 'AdGroupId', 'Status', 'State'],
    'TextAdFieldNames': ['Title', 'Text', 'Href', 'DisplayUrlPath',
                         'SitelinkSetId', 'AdImageHash'],
    'Page': {'Limit': 100, 'Offset': 0},
}})
d = json.loads(text)
ads = d['result']['Ads']
lines = []
ok = 0
for a in sorted(ads, key=lambda x: x['AdGroupId']):
    ta = a.get('TextAd') or {}
    sl = ta.get('SitelinkSetId')
    dp = ta.get('DisplayUrlPath')
    img = ta.get('AdImageHash')
    tl = len(ta.get('Title') or '')
    xl = len(ta.get('Text') or '')
    flags = []
    if not sl:
        flags.append('NO_SITELINK')
    if not dp:
        flags.append('NO_DISPLAYPATH')
    if tl > 56:
        flags.append('TITLE_LONG')
    if xl > 81:
        flags.append('TEXT_LONG')
    if not flags:
        ok += 1
    lines.append('%-20s %-12s T=%2d X=%2d sl=%s dp=%-17s img=%-8s %s' % (
        a['Id'], a['AdGroupId'], tl, xl,
        'Y' if sl else 'N', dp or '-', 'Y' if img else 'N',
        'OK' if not flags else ','.join(flags)))
lines.append('')
lines.append('完整度: %d/%d' % (ok, len(ads)))
open(r'D:\20261126-cis-ads\final-verify.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines))
