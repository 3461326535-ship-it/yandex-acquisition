import json
from collections import defaultdict

raw = open(r'D:\20261126-cis-ads\rpt-sess.tsv', encoding='utf-8-sig').read()
lines = [l for l in raw.splitlines() if l.strip()]
hdr = lines[1].split('\t')
rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:]]

byday = defaultdict(lambda: {'clicks': 0, 'sessions': 0, 'cost': 0.0, 'conv': 0})
bycamp = defaultdict(lambda: {'clicks': 0, 'sessions': 0, 'cost': 0.0, 'conv': 0})

for r in rows:
    c = int(r['Clicks'])
    s = int(r.get('Sessions') or 0)
    cost = float(r['Cost'])
    cv = int(r.get('Conversions') or 0)
    for tgt, key in ((byday, r['Date']), (bycamp, r['CampaignName'])):
        tgt[key]['clicks'] += c
        tgt[key]['sessions'] += s
        tgt[key]['cost'] += cost
        tgt[key]['conv'] += cv

out = []
out.append('=== 点击 vs Metrica会话（按天）===')
out.append('%-12s %7s %9s %8s %9s %5s' % ('Date', 'Clicks', 'Sessions', 'Match%', 'Cost', 'Conv'))
tc = ts = 0
for d in sorted(byday):
    v = byday[d]
    tc += v['clicks']; ts += v['sessions']
    pct = (v['sessions'] / v['clicks'] * 100) if v['clicks'] else 0
    out.append('%-12s %7d %9d %7.0f%% %9.2f %5d' % (d, v['clicks'], v['sessions'], pct, v['cost'], v['conv']))
out.append('')
out.append('合计: 点击 %d / 会话 %d / 到达率 %.0f%%' % (tc, ts, (ts / tc * 100) if tc else 0))
out.append('')
out.append('=== 按系列 ===')
out.append('%-34s %7s %9s %8s %9s %5s' % ('Campaign', 'Clicks', 'Sessions', 'Match%', 'Cost', 'Conv'))
for k, v in sorted(bycamp.items(), key=lambda x: -x[1]['clicks']):
    pct = (v['sessions'] / v['clicks'] * 100) if v['clicks'] else 0
    out.append('%-34s %7d %9d %7.0f%% %9.2f %5d' % (k, v['clicks'], v['sessions'], pct, v['cost'], v['conv']))

open(r'D:\20261126-cis-ads\sessions-analysis.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
