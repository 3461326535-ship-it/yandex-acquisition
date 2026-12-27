"""分析 Google 关键词报告：找出真正带来转化的关键词，并按俄语市场筛选。"""
import csv
from pathlib import Path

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


kws = read('搜索关键字报告.csv')
lines = []

# 1. 所有有转化的关键词
conv_kws = []
for k in kws:
    conv = num(k.get('转化次数'))
    if conv > 0:
        conv_kws.append({
            'kw': k.get('关键字', ''),
            'match': k.get('匹配类型', ''),
            'group': k.get('广告组', ''),
            'camp': k.get('广告系列', ''),
            'impr': num(k.get('展示次数')),
            'clicks': num(k.get('互动次数')),
            'cost': num(k.get('费用')),
            'conv': conv,
            'cpa': num(k.get('每次转化费用')),
            'ctr': k.get('互动率', ''),
        })

lines.append('=' * 100)
lines.append('Google Ads 有转化的关键词（共 %d 个）' % len(conv_kws))
lines.append('=' * 100)
lines.append('%-56s %-10s %6s %6s %9s %5s %9s' % ('关键词', '匹配', '展示', '点击', '费用$', '转化', 'CPA$'))
for k in sorted(conv_kws, key=lambda x: -x['conv'])[:60]:
    lines.append('%-56s %-10s %6d %6d %9.2f %5d %9.2f' % (
        k['kw'][:56], k['match'][:10], k['impr'], k['clicks'],
        k['cost'], k['conv'], k['cpa']))

lines.append('')
lines.append('--- 按转化数排名 TOP 30 ---')
for i, k in enumerate(sorted(conv_kws, key=lambda x: -x['conv'])[:30], 1):
    lines.append('%2d. %-50s 转化=%-3d CPA=$%-7.2f 组=%s' % (
        i, k['kw'][:50], k['conv'], k['cpa'], k['group'][:30]))

# 2. 俄语关键词
lines.append('')
lines.append('=' * 100)
lines.append('俄语关键词（含西里尔字母）表现')
lines.append('=' * 100)
ru = []
for k in kws:
    kw = k.get('关键字', '')
    if any('\u0400' <= ch <= '\u04FF' for ch in kw):
        ru.append({
            'kw': kw, 'match': k.get('匹配类型', ''),
            'impr': num(k.get('展示次数')), 'clicks': num(k.get('互动次数')),
            'cost': num(k.get('费用')), 'conv': num(k.get('转化次数')),
            'cpa': num(k.get('每次转化费用')), 'group': k.get('广告组', ''),
            'status': k.get('状态', ''),
        })
lines.append('俄语关键词总数: %d' % len(ru))
ru_conv = [x for x in ru if x['conv'] > 0]
lines.append('其中有转化: %d' % len(ru_conv))
lines.append('')
lines.append('%-52s %-8s %6s %6s %9s %5s' % ('关键词', '匹配', '展示', '点击', '费用$', '转化'))
for k in sorted(ru, key=lambda x: (-x['conv'], -x['cost']))[:50]:
    lines.append('%-52s %-8s %6d %6d %9.2f %5d' % (
        k['kw'][:52], k['match'][:8], k['impr'], k['clicks'], k['cost'], k['conv']))

Path(r'D:\20261126-cis-ads\google-analysis-2.txt').write_text('\n'.join(lines), encoding='utf-8')
print('written', len(conv_kws), 'converting kws,', len(ru), 'russian kws')
