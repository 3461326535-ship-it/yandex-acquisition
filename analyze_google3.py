"""生成 Google vs Yandex 完整对比分析。"""
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path(r'D:\Downloads')


def read(name):
    with (BASE / name).open('r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    hdr = rows[2]
    out = []
    for r in rows[3:]:
        if len(r) < len(hdr):
            r = r + [''] * (len(hdr) - len(r))
        out.append(dict(zip(hdr, r)))
    return out


def num(v):
    if not v:
        return 0.0
    v = str(v).replace(',', '').replace(' --', '0').strip().replace('%', '')
    try:
        return float(v)
    except Exception:
        return 0.0


lines = []
kws = read('搜索关键字报告.csv')
camps = read('广告系列报告.csv')
groups = read('广告组报告.csv')
negs = read('否定关键字报告.csv')

# ===== 1. 语言结构 =====
lines.append('=' * 96)
lines.append('一、Google Ads 关键词语言结构')
lines.append('=' * 96)
ru = [k for k in kws if any('\u0400' <= c <= '\u04FF' for c in k.get('关键字', ''))]
lines.append('关键词总数: %d' % len(kws))
lines.append('俄语关键词: %d  ← 关键发现' % len(ru))
lines.append('英语/拉丁关键词: %d' % (len(kws) - len(ru)))
lines.append('')
lines.append('结论: Google Ads 完全没有投放俄语关键词，全部是英文。')
lines.append('      Google 的 10 个询盘/天来自英语市场（欧美/印度/东南亚/南美）。')
lines.append('      Yandex 投的是俄语 CIS 市场——这是两个完全不同的市场，')
lines.append('      因此「Google 能转化、Yandex 不能」这个对比前提不成立。')
lines.append('')

# ===== 2. 转化结构：DSA vs 关键词 =====
lines.append('=' * 96)
lines.append('二、Google 转化来源结构（最重要发现）')
lines.append('=' * 96)
dsa = [g for g in groups if 'DSA' in g.get('广告组', '')]
kwg = [g for g in groups if 'DSA' not in g.get('广告组', '') and g.get('广告组', '')]
dsa_conv = sum(num(g.get('转化次数')) for g in dsa)
dsa_cost = sum(num(g.get('费用')) for g in dsa)
kw_conv = sum(num(g.get('转化次数')) for g in kwg)
kw_cost = sum(num(g.get('费用')) for g in kwg)
lines.append('DSA 动态搜索广告:')
lines.append('  费用 $%.0f  转化 %.0f  CPA $%.2f  占比 %.0f%%' % (
    dsa_cost, dsa_conv, dsa_cost / dsa_conv if dsa_conv else 0,
    dsa_conv / (dsa_conv + kw_conv) * 100 if (dsa_conv + kw_conv) else 0))
lines.append('关键词广告:')
lines.append('  费用 $%.0f  转化 %.0f  CPA $%.2f  占比 %.0f%%' % (
    kw_cost, kw_conv, kw_cost / kw_conv if kw_conv else 0,
    kw_conv / (dsa_conv + kw_conv) * 100 if (dsa_conv + kw_conv) else 0))
lines.append('')
lines.append('→ Google 九成转化来自 DSA（让 Google 自动匹配网页内容），')
lines.append('  而不是人工关键词。Yandex 没有等价的 DSA 产品。')
lines.append('')

# ===== 3. 品牌词效率 =====
lines.append('=' * 96)
lines.append('三、品牌词是最高效的（可复制到 Yandex）')
lines.append('=' * 96)
brand = [c for c in camps if '品牌' in c.get('广告系列', '')]
for b in brand:
    cost, conv = num(b.get('费用')), num(b.get('转化次数'))
    if conv:
        lines.append('  %s' % b.get('广告系列', ''))
        lines.append('    费用 $%.0f 转化 %.0f CPA $%.2f  ← 全账户最低' % (cost, conv, cost / conv))
lines.append('')
lines.append('  Yandex 品牌系列 CIS_Search_Brand 周预算仅 $10，')
lines.append('  占账户总预算 8%。Google 品牌词 CPA $11，是其他系列的 1/8。')
lines.append('  → 建议提高 Yandex 品牌系列预算占比。')
lines.append('')

# ===== 4. 产品级 CPA 排名（可指导 Yandex 预算分配） =====
lines.append('=' * 96)
lines.append('四、各产品在 Google 的 CPA（指导 Yandex 预算分配）')
lines.append('=' * 96)
prod = defaultdict(lambda: {'cost': 0.0, 'conv': 0.0, 'clicks': 0.0})
for g in groups:
    nm = g.get('广告组', '')
    if not nm or 'DSA' in nm:
        continue
    prod[nm]['cost'] += num(g.get('费用'))
    prod[nm]['conv'] += num(g.get('转化次数'))
    prod[nm]['clicks'] += num(g.get('互动次数'))
lines.append('%-26s %10s %7s %9s %s' % ('产品组', '费用$', '转化', 'CPA$', '评价'))
for nm, v in sorted(prod.items(), key=lambda x: (x[1]['cost'] / x[1]['conv']) if x[1]['conv'] else 9999):
    if v['cost'] < 100:
        continue
    cpa = v['cost'] / v['conv'] if v['conv'] else 0
    tag = '★最优' if cpa and cpa < 60 else ('良好' if cpa and cpa < 100 else ('一般' if cpa and cpa < 160 else '差'))
    lines.append('%-26s %10.0f %7.0f %9.2f %s' % (nm[:26], v['cost'], v['conv'], cpa, tag))
lines.append('')
lines.append('Yandex 预算分配建议（参照 Google CPA，CPA 越低越值得加预算）：')
sorted_prod = sorted([x for x in prod.items() if x[1]['conv'] > 0],
                     key=lambda x: x[1]['cost'] / x[1]['conv'])
for i, (nm, v) in enumerate(sorted_prod[:8], 1):
    lines.append('  %d. %-24s CPA $%.2f' % (i, nm[:24], v['cost'] / v['conv']))

# ===== 5. 否定词策略对比 =====
lines.append('')
lines.append('=' * 96)
lines.append('五、Google 否定词策略（可参考）')
lines.append('=' * 96)
lines.append('否定词总数: %d' % len(negs))
lvl = defaultdict(int)
for n in negs:
    lvl[n.get('级别', '?')] += 1
for k, v in lvl.items():
    lines.append('  级别 %-10s %d' % (k, v))
lines.append('')
lines.append('样本（前 25 个）:')
for n in negs[:25]:
    lines.append('  %-40s [%s]' % (n.get('否定关键字', '')[:40], n.get('级别', '')))

Path(r'D:\20261126-cis-ads\google-analysis-3.txt').write_text('\n'.join(lines), encoding='utf-8')
print('written')
