import json
import re
from collections import defaultdict

raw = open(r'D:\20261126-cis-ads\sqt-1202.tsv', encoding='utf-8-sig').read()
lines = [l for l in raw.splitlines() if l.strip()]
hdr = lines[1].split('\t')
rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:]]

tot_i = sum(int(r['Impressions']) for r in rows)
tot_c = sum(int(r['Clicks']) for r in rows)
tot_cost = sum(float(r['Cost']) for r in rows)

rules = [
    ('熏肉/食品', r'копч|колбас|сыровял|окорок|сало|грудинк|форел|мясо|рецепт|хобби|hobby|смок|сетка нерж|вертел'),
    ('汽修诊断', r'диагностическ|автоэлектрик|осциллограф|адсорбер|дпкв|разъем|вася диагност|акб|аккумулятор|ваз|глохнет'),
    ('音频功放', r'усилитель звук|усилитель для колон|колонк|bluetooth|din магнит|автомобильный усилител|el34|ламповый усилител|сабвуфер|акустическ'),
    ('射频频谱/金属分析', r'анализатор спектра|радиочастот|анализатор металлов|газоанализатор|рамановск|ик спектрометр|химэксперт|микросенс'),
    ('柴油发电机', r'дизель|dizel|электрогенератор|эсд \d|эсд 10|генератор эсд'),
    ('电能质量分析仪', r'качества электроэнергии|janitza|schneider|pm8000|abb m4m|пкэ|s510'),
    ('录音棚隔音房', r'whisper room|звукоизоляц|для музыкант|вокальн|студи'),
    ('消费电子/DIY', r'diy kit|заказ|наушник|телевизор|ремонт телевизор|паяльн'),
]

cat = defaultdict(lambda: {'i': 0, 'c': 0, 'cost': 0.0, 'q': 0})
junk = {'i': 0, 'c': 0, 'cost': 0.0, 'q': 0}
clean = []
for r in rows:
    q = r['Query'].lower()
    hit = None
    for name, pat in rules:
        if re.search(pat, q):
            hit = name
            break
    item = {'q': r['Query'], 'g': r['AdGroupId'], 'i': int(r['Impressions']),
            'c': int(r['Clicks']), 'cost': float(r['Cost'])}
    if hit:
        cat[hit]['i'] += item['i']; cat[hit]['c'] += item['c']
        cat[hit]['cost'] += item['cost']; cat[hit]['q'] += 1
        junk['i'] += item['i']; junk['c'] += item['c']
        junk['cost'] += item['cost']; junk['q'] += 1
    else:
        clean.append(item)

out = []
out.append('=== 12-01 ~ 12-02 搜索词 ===')
out.append('总 %d 展现 / %d 点击 / $%.2f / %d 条' % (tot_i, tot_c, tot_cost, len(rows)))
if tot_i:
    out.append('垃圾 %d 展现 (%.0f%%) / %d 点击 / $%.2f / %d 条' % (
        junk['i'], junk['i'] / tot_i * 100, junk['c'], junk['cost'], junk['q']))
out.append('')
out.append('--- 垃圾分类 ---')
for name, v in sorted(cat.items(), key=lambda x: -x[1]['i']):
    out.append('  %-18s %4d展现 %3d点击 $%6.2f %3d条' % (name, v['i'], v['c'], v['cost'], v['q']))
out.append('')
out.append('--- 有效查询 Top 30 ---')
for x in sorted(clean, key=lambda y: -y['i'])[:30]:
    out.append('  %3d %2d  %s' % (x['i'], x['c'], x['q'][:72]))
out.append('')
out.append('--- 按组统计 ---')
g = defaultdict(lambda: [0, 0])
for r in rows:
    g[r['AdGroupId']][0] += int(r['Impressions'])
    g[r['AdGroupId']][1] += int(r['Clicks'])
for k, v in sorted(g.items(), key=lambda x: -x[1][0]):
    out.append('  %s  %4d展现 %3d点击' % (k, v[0], v[1]))

open(r'D:\20261126-cis-ads\analysis-1202.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
