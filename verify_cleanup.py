import json
raw = open(r'D:\20261126-cis-ads\cis-cleanup-round3-result.json', 'rb').read()
for enc in ('utf-16', 'utf-16-le', 'utf-8-sig', 'utf-8'):
    try:
        d = json.loads(raw.decode(enc))
        break
    except Exception:
        continue

lines = []
lines.append('=== 暂停的关键词 ===')
for k in d['verification'][0]['current']:
    lines.append('  %s  %-42s %s' % (k['Id'], k['Keyword'], k['State']))

lines.append('')
lines.append('=== P12 温湿度箱 关键词（%d 个）===' % len(d['verification'][1]['current']))
for t in d['verification'][1]['current']:
    lines.append('  ' + t)

lines.append('')
lines.append('=== 否定词复查（共 %d 项）===' % len(d['verification']))
for v in d['verification']:
    if 'ids' in v and isinstance(v['ids'], list) and v.get('current') and isinstance(v['current'][0], dict) and 'NegativeKeywords' in v['current'][0]:
        for g in v['current']:
            items = (g.get('NegativeKeywords') or {}).get('Items') or []
            lines.append('  group %s  %s  否定词 %d' % (g['Id'], g.get('Name', ''), len(items)))

open(r'D:\20261126-cis-ads\cleanup-verify.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('written')
