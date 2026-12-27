"""分析 Yandex 搜索词报告：找浪费与机会。"""
import collections
import sys

path = r'D:\20261126-cis-ads\sq-20261211.tsv'
rows = []
with open(path, encoding='utf-16') as fh:
    header = None
    for line in fh:
        line = line.rstrip('\n')
        if not line or line.startswith('"'):
            continue
        parts = line.split('\t')
        if parts[0] == 'CampaignName':
            header = parts
            continue
        if header and len(parts) == len(header):
            rows.append(dict(zip(header, parts)))

print('rows', len(rows))

by_camp = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])
for r in rows:
    c = by_camp[r['CampaignName']]
    c[0] += int(float(r['Impressions'] or 0))
    c[1] += int(float(r['Clicks'] or 0))
    c[2] += float(r['Cost'] or 0)
    c[3] += float(r['Conversions'] or 0)

print('\n== 各系列 ==')
for name, (imp, clk, cost, conv) in sorted(by_camp.items(), key=lambda kv: -kv[1][2]):
    ctr = clk / imp * 100 if imp else 0
    cpc = cost / clk if clk else 0
    print('%-38s imp=%5d clk=%4d ctr=%5.1f%% cost=$%7.2f cpc=$%5.2f conv=%.0f' % (name, imp, clk, ctr, cost, cpc, conv))

print('\n== 花费最高的 25 个查询 ==')
for r in sorted(rows, key=lambda r: -float(r['Cost'] or 0))[:25]:
    print('%-38s %-55s clk=%3s cost=$%6.2f conv=%s' % (
        r['CampaignName'], r['Query'][:55], r['Clicks'], float(r['Cost'] or 0), r['Conversions']))

# 明显无关词（人物/无关商品）
noise_terms = ['видеокарт', 'водное поло', 'хирург', 'биография', 'дизайнер', 'сердобск',
               'нлмк', 'ртищево', 'батарейк', 'cr123', 'cr2', 'плоскомер', 'нагнетатель',
               'центрифуг', 'ашан', 'что это', 'своими руками', 'реферат', 'курсов']
print('\n== 疑似无关查询（按花费） ==')
noise_cost = 0.0
for r in sorted(rows, key=lambda r: -float(r['Cost'] or 0)):
    q = r['Query'].lower()
    if any(t in q for t in noise_terms) and float(r['Cost'] or 0) > 0:
        noise_cost += float(r['Cost'] or 0)
        print('%-38s %-55s cost=$%5.2f' % (r['CampaignName'], r['Query'][:55], float(r['Cost'] or 0)))
print('noise cost total: $%.2f' % noise_cost)
