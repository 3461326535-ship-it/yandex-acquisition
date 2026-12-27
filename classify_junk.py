import json, re
from collections import defaultdict

d = json.load(open(r'D:\20261126-cis-ads\analysis-1130.json', encoding='utf-8'))
rows = d['all_queries']
tot_i = sum(r['i'] for r in rows)
tot_c = sum(r['c'] for r in rows)
tot_cost = sum(r['cost'] for r in rows)

# 分类规则：按语义污染源
rules = [
    ('熏肉/食品', r'копч|колбас|сыровял|окорок|сало|грудинк|форел|мясо|рецепт|хобби|hobby|смок|продукт|сетка нерж|вертел'),
    ('汽修诊断', r'диагностическ|автоэлектрик|осциллограф|адсорбер|дпкв|разъем|вася диагност|акб|аккумулятор|ваз|глохнет|зажигани'),
    ('射频频谱/金属分析', r'анализатор спектра|радиочастот|анализатор металлов|газоанализатор|рамановск|ик спектрометр|химэксперт|микросенс|лис 03|лис 3 '),
    ('柴油发电机(ЭСД歧义)', r'дизель|dizel|электрогенератор|эсд \d|эсд 10|генератор эсд'),
    ('电能质量分析仪(非本品)', r'качества электроэнергии|janitza|schneider|pm8000|abb m4m|пкэ|s510'),
    ('录音棚隔音房(非本品)', r'whisper room|звукоизоляц|для музыкант|вокальн|студи'),
    ('家用/建材', r'покрасочная камера|сушк|инкубатор|холодильник|кондиционер|пенопласт|древесин|пчел'),
]

cat = defaultdict(lambda: {'i': 0, 'c': 0, 'cost': 0.0, 'q': 0})
junk_total = {'i': 0, 'c': 0, 'cost': 0.0, 'q': 0}
for r in rows:
    q = r['q'].lower()
    hit = None
    for name, pat in rules:
        if re.search(pat, q):
            hit = name
            break
    if hit:
        cat[hit]['i'] += r['i']; cat[hit]['c'] += r['c']
        cat[hit]['cost'] += r['cost']; cat[hit]['q'] += 1
        junk_total['i'] += r['i']; junk_total['c'] += r['c']
        junk_total['cost'] += r['cost']; junk_total['q'] += 1

print('=== 11-29~11-30 搜索词构成 ===')
print('总: %d 展现 / %d 点击 / $%.2f / %d 条查询' % (tot_i, tot_c, tot_cost, len(rows)))
print('垃圾: %d 展现 (%.0f%%) / %d 点击 (%.0f%%) / $%.2f (%.0f%%) / %d 条' % (
    junk_total['i'], junk_total['i']/tot_i*100, junk_total['c'], junk_total['c']/max(tot_c,1)*100,
    junk_total['cost'], junk_total['cost']/tot_cost*100, junk_total['q']))
print()
for name, v in sorted(cat.items(), key=lambda x: -x[1]['i']):
    print('%-22s %4d展现 %3d点击 $%6.2f  %3d条' % (name, v['i'], v['c'], v['cost'], v['q']))
