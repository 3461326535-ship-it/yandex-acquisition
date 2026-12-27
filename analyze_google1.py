"""分析 Google Ads 数据：找出真正转化的关键词、广告组结构、否定词策略。"""
import csv
import re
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
    v = str(v).replace(',', '').replace(' --', '0').strip()
    v = v.replace('%', '')
    try:
        return float(v)
    except Exception:
        return 0.0


lines = []

# ---------- 广告系列 ----------
camps = read('广告系列报告.csv')
lines.append('=' * 90)
lines.append('广告系列表现（2026-01-01 ~ 2026-12-03）')
lines.append('=' * 90)
lines.append('%-42s %10s %8s %7s %7s %9s %8s' % (
    '系列', '费用$', '点击', '转化', 'Conv%', 'CPA$', 'CTR%'))
tot_cost = tot_conv = tot_click = 0
crows = []
for c in camps:
    cost = num(c.get('费用'))
    conv = num(c.get('转化次数'))
    clicks = num(c.get('点击次数'))
    if cost <= 0:
        continue
    cpa = cost / conv if conv else 0
    ctr = num(c.get('点击率'))
    crows.append((c.get('广告系列', ''), cost, clicks, conv, cpa, ctr, c.get('状况原因', '')))
    tot_cost += cost
    tot_conv += conv
    tot_click += clicks
for r in sorted(crows, key=lambda x: -x[1]):
    lines.append('%-42s %10.2f %8d %7d %6.1f%% %9.2f %7.2f%%' % (
        r[0][:42], r[1], r[2], r[3], (r[3] / r[1] * 100) if r[1] else 0, r[4], r[5]))
lines.append('-' * 90)
lines.append('%-42s %10.2f %8d %7d %6.1f%%' % (
    '合计', tot_cost, tot_click, tot_conv, (tot_conv / tot_click * 100) if tot_click else 0))
lines.append('')

# ---------- 广告组：找出有转化的 ----------
groups = read('广告组报告.csv')
lines.append('=' * 90)
lines.append('广告组表现（按转化排序，仅列出有花费的）')
lines.append('=' * 90)
lines.append('%-26s %-38s %8s %6s %5s %8s' % ('广告组', '归属系列', '费用$', '点击', '转化', 'CPA$'))
grows = []
for g in groups:
    cost = num(g.get('费用'))
    if cost <= 0:
        continue
    conv = num(g.get('转化次数'))
    clicks = num(g.get('互动次数'))
    grows.append((g.get('广告组', ''), g.get('广告系列', ''), cost, clicks, conv,
                  cost / conv if conv else 0))
for r in sorted(grows, key=lambda x: (-x[4], -x[2])):
    lines.append('%-26s %-38s %8.2f %6d %5d %8.2f' % (
        r[0][:26], r[1][:38], r[2], r[3], r[4], r[5]))

lines.append('')
lines.append('--- 有转化的广告组 ---')
for r in sorted([x for x in grows if x[4] > 0], key=lambda x: -x[4]):
    lines.append('  %-24s 转化=%3d  费用=$%8.2f  CPA=$%7.2f  系列=%s' % (
        r[0][:24], r[4], r[2], r[5], r[1][:34]))
lines.append('')

Path(r'D:\20261126-cis-ads\google-analysis-1.txt').write_text('\n'.join(lines), encoding='utf-8')
print('part1 written')
