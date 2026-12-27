import json
from collections import defaultdict

# 读取 11-29~11-30 搜索词
raw = open(r'D:\20261126-cis-ads\sqt-1129-1130.tsv', encoding='utf-8-sig').read()
lines = [l for l in raw.splitlines() if l.strip()]
hdr = lines[1].split('\t')
rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:]]

# 读取 P12 当前否定词
neg = json.loads(open(r'D:\20261126-cis-ads\neg-after2.json', encoding='utf-8-sig').read())
p12 = [g for g in neg['result']['AdGroups'] if g['Id'] == 5832353372][0]
p12_items = p12['NegativeKeywords']['Items']

out = {'p12_negatives': p12_items}

# P12 中所有含 копч 的查询
kopch = [r for r in rows if 'копч' in r['Query'].lower()]
out['p12_kopch_queries'] = [
    {'q': r['Query'], 'i': int(r['Impressions']), 'c': int(r['Clicks'])}
    for r in sorted(kopch, key=lambda x: -int(x['Impressions']))
]
out['kopch_total'] = {
    'queries': len(kopch),
    'impr': sum(int(r['Impressions']) for r in kopch),
    'clicks': sum(int(r['Clicks']) for r in kopch),
    'cost': round(sum(float(r['Cost']) for r in kopch), 2),
}

# 全量：按组统计 + 全部查询导出，供人工判断
by_group = defaultdict(lambda: {'i': 0, 'c': 0, 'q': 0})
for r in rows:
    g = by_group[r['AdGroupId']]
    g['i'] += int(r['Impressions'])
    g['c'] += int(r['Clicks'])
    g['q'] += 1
out['by_group'] = dict(by_group)

out['all_queries'] = [
    {'q': r['Query'], 'g': r['AdGroupId'], 'i': int(r['Impressions']),
     'c': int(r['Clicks']), 'cost': float(r['Cost'])}
    for r in sorted(rows, key=lambda x: -int(x['Impressions']))
]

json.dump(out, open(r'D:\20261126-cis-ads\analysis-1130.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('ok')
