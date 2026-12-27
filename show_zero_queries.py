"""挑出 Lighting 零点击的搜索词（按展示排序）。"""
import csv
import io

raw = open(r'D:\20261126-cis-ads\sq-light-1218.tsv', encoding='utf-16').read()
lines = [l for l in raw.splitlines() if l.strip()]
start = next(i for i, l in enumerate(lines) if l.startswith('CampaignName'))
rows = list(csv.DictReader(io.StringIO('\n'.join(lines[start:])), delimiter='\t'))
light = [r for r in rows if 'Lighting' in r.get('CampaignName', '')]
zero = [r for r in light if float(r.get('Clicks') or 0) == 0]
zero.sort(key=lambda r: -float(r.get('Impressions') or 0))
tot = sum(float(r['Impressions']) for r in zero)
print('lighting queries', len(light), 'zero-click', len(zero), 'imp', tot)
for r in zero[:45]:
    print('%4.0f  %s' % (float(r['Impressions']), r['Query'][:70]))
