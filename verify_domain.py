"""核实三件事：
1. Google Ads 转化的落地页域名（是否 ru.lisungroup.com）
2. 计数器 45633777 是否同时装在英文站
3. Google Ads 最终到达网址
"""
import csv
import json
import re
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
out = []


def m(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


# ---------- 1. Google Ads 转化按落地页域名 ----------
out.append('=' * 90)
out.append('1. Google Ads 来源的会话，按落地页完整URL（最近7天）')
out.append('=' * 90)
try:
    d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
           'metrics': 'ym:s:visits', 'dimensions': 'ym:s:startURL',
           'filters': "ym:s:lastAdvEngine=='Google Ads'",
           'sort': '-ym:s:visits', 'limit': 15})
    rows = d.get('data', [])
    if not rows:
        out.append('  (无数据，尝试不过滤)')
        d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
               'metrics': 'ym:s:visits', 'dimensions': 'ym:s:startURL',
               'sort': '-ym:s:visits', 'limit': 15})
        rows = d.get('data', [])
    for row in rows:
        u = row['dimensions'][0].get('name', '') if row.get('dimensions') else ''
        out.append('  %-80s %d' % (u[:80], int(float(row['metrics'][0]))))
except Exception as e:
    out.append('  ERR %s' % str(e)[:200])

# ---------- 2. 域名分布 ----------
out.append('')
out.append('=' * 90)
out.append('2. 全部会话按域名分布（最近7天）')
out.append('=' * 90)
try:
    d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
           'metrics': 'ym:s:visits', 'dimensions': 'ym:s:domain',
           'sort': '-ym:s:visits', 'limit': 20})
    for row in d.get('data', []):
        nm = row['dimensions'][0].get('name', '') if row.get('dimensions') else '?'
        out.append('  %-40s %d' % (str(nm)[:40], int(float(row['metrics'][0]))))
except Exception as e:
    out.append('  ERR %s' % str(e)[:200])

# ---------- 3. Google Ads 最终到达网址 ----------
out.append('')
out.append('=' * 90)
out.append('3. Google Ads 关键词报告里的最终到达网址')
out.append('=' * 90)
try:
    with (Path(r'D:\Downloads') / '搜索关键字报告.csv').open('r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    hdr = rows[2]
    urls = defaultdict(lambda: {'cost': 0.0, 'conv': 0.0})
    for r in rows[3:]:
        if len(r) < len(hdr):
            r = r + [''] * (len(hdr) - len(r))
        rec = dict(zip(hdr, r))
        u = (rec.get('最终到达网址') or '').strip()
        if not u:
            continue
        try:
            cost = float(str(rec.get('费用', '0')).replace(',', '') or 0)
            conv = float(str(rec.get('转化次数', '0')).replace(',', '') or 0)
        except Exception:
            cost, conv = 0, 0
        urls[u]['cost'] += cost
        urls[u]['conv'] += conv
    out.append('  不同最终到达网址数量: %d' % len(urls))
    for u, v in sorted(urls.items(), key=lambda x: -x[1]['cost'])[:20]:
        out.append('  %-72s $%-8.0f 转化%.0f' % (u[:72], v['cost'], v['conv']))
except Exception as e:
    out.append('  ERR %s' % str(e)[:200])

Path(r'D:\20261126-cis-ads\domain-check.txt').write_text('\n'.join(out), encoding='utf-8')
print('written')
