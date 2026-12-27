import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

IDS = [1529801864, 1529802298, 1529802301, 1529802305, 1529802309, 1529802313,
       1529802319, 1529802325, 1529802331, 1529802333, 1529802336, 1529802416,
       1529802420, 1529802425, 1529802427, 1529802431, 1529802434, 1529802437,
       1529802518, 1529802524]

status, headers, text = cli.post('sitelinks', {'method': 'get', 'params': {
    'SelectionCriteria': {'Ids': IDS},
    'FieldNames': ['Id', 'Sitelinks'],
    'Page': {'Limit': 100, 'Offset': 0},
}})
try:
    d = json.loads(text)
except Exception:
    print('raw', text[:800])
    sys.exit()

if d.get('error'):
    print('ERR', json.dumps(d['error'], ensure_ascii=False))
    sys.exit()

sets = (d.get('result') or {}).get('SitelinksSets') or []
print('found', len(sets), 'of', len(IDS))
lines = []
for s in sets:
    items = s.get('Sitelinks') or []
    lines.append('Set %s (%d links)' % (s['Id'], len(items)))
    for it in items:
        lines.append('   %-34s %s' % (it.get('Title'), it.get('Href')))
open(r'D:\20261126-cis-ads\sitelinks-verify.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines[:24]))
