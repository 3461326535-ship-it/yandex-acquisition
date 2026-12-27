import json
raw = open(r'D:\20261126-cis-ads\ads-now.json', 'rb').read()
for enc in ('utf-16', 'utf-16-le', 'utf-8-sig', 'utf-8'):
    try:
        d = json.loads(raw.decode(enc))
        break
    except Exception:
        continue

lines = []
for a in d['result']['Ads']:
    ta = a.get('TextAd') or {}
    lines.append('Ad %s  Group %s  %s' % (a['Id'], a['AdGroupId'], a.get('Status')))
    lines.append('  Title : %s' % (ta.get('Title') or ''))
    lines.append('  Text  : %s' % (ta.get('Text') or ''))
    lines.append('  Href  : %s' % (ta.get('Href') or ''))
    lines.append('  Sitelinks: %s   VCard: %s   DisplayUrl: %s' % (
        ta.get('SitelinkSetId'), ta.get('VCardId'), ta.get('DisplayUrlPath')))
    lines.append('')
open(r'D:\20261126-cis-ads\ads-now.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('ok', len(d['result']['Ads']))
