"""查 JL 系列在 ERP 的全部细分产品，找 IP 防水测试相关的型号与价格区间。"""
import json

d = json.load(open(r'D:\20261126-cis-ads\erp-products-raw.json', encoding='utf-8'))
items = d['items']


def g(o, k, idx=0):
    v = o.get(k) or []
    return (v[idx] if len(v) > idx else '') or ''


lines = []
lines.append('=== 全部 JL-* 产品（ERP）===')
lines.append('%-28s %-40s %-10s %-24s' % ('编码', '英文名', 'USD', '分类'))
lines.append('-' * 110)
jl = []
for it in items:
    c = g(it, 'code')
    if c.upper().startswith('JL-') or c.upper() == 'JL-X':
        jl.append(it)
        lines.append('%-28s %-40s %-10s %-24s' % (
            c[:28], g(it, 'name_en')[:40], g(it, 'price_usd'), g(it, 'category_name')[:24]))
lines.append('')
lines.append('JL 系列共 %d 条' % len(jl))

# 价格统计
prices = []
for it in jl:
    p = g(it, 'price_usd')
    try:
        v = float(p)
        if v > 0:
            prices.append(v)
    except Exception:
        pass
lines.append('')
if prices:
    lines.append('有效价格 %d 个：min=%.0f max=%.0f' % (len(prices), min(prices), max(prices)))

# 再看 IP/waterproof 分类的全部产品
lines.append('')
lines.append('=== 按分类 "IP" 或 "waterproof" 查全部产品 ===')
lines.append('%-28s %-40s %-10s' % ('编码', '英文名', 'USD'))
lines.append('-' * 84)
for it in items:
    cat = g(it, 'category_name').lower()
    nm = g(it, 'name_en').lower()
    if 'waterproof' in cat or 'ip ' in cat or 'waterproof' in nm or 'ingress' in nm:
        lines.append('%-28s %-40s %-10s' % (
            g(it, 'code')[:28], g(it, 'name_en')[:40], g(it, 'price_usd')))

open(r'D:\20261126-cis-ads\erp-jl.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('jl count', len(jl))
