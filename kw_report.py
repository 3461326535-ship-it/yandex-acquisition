import json
raw = open(r'D:\20261126-cis-ads\rpt-kw1130.tsv', encoding='utf-8-sig').read()
lines = [l for l in raw.splitlines() if l.strip()]
hdr = lines[1].split('\t')
rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:]]
out = []
for r in sorted(rows, key=lambda x: -int(x['Impressions'])):
    out.append({
        'crit': r['Criteria'],
        'ag': r['AdGroupId'],
        'impr': int(r['Impressions']),
        'clicks': int(r['Clicks']),
        'cost': float(r['Cost']),
    })
json.dump(out, open(r'D:\20261126-cis-ads\kw-perf-1130.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('ok', len(out))
