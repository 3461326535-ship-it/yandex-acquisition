import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

status, headers, text = cli.post('sitelinks', {'method': 'get', 'params': {
    'SelectionCriteria': {},
    'FieldNames': ['Id', 'Sitelinks'],
    'Page': {'Limit': 100, 'Offset': 0},
}})
d = json.loads(text)
sets = (d.get('result') or {}).get('SitelinksSets') or []
print('sitelink sets:', len(sets))
lines = []
for s in sets:
    items = s.get('Sitelinks') or []
    lines.append('Set %s  (%d links)' % (s['Id'], len(items)))
    for it in items:
        lines.append('   %-32s %s' % (it.get('Title'), it.get('Href')))
open(r'D:\20261126-cis-ads\sitelinks-verify.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines[:20]))
