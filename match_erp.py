"""从 ERP 2144 个产品中匹配出 Yandex 20 个目标产品的 ERP 数据。"""
import json
from pathlib import Path

d = json.load(open(r'D:\20261126-cis-ads\erp-products-raw.json', encoding='utf-8'))
items = d['items']


def g(o, k, idx=0):
    v = o.get(k) or []
    return (v[idx] if len(v) > idx else '') or ''


# 20 个目标产品的 ERP 型号关键词
TARGETS = {
    'P01_LSG-6000': ['LSG-6000'],
    'P02_LPCE-2': ['LPCE-2', 'LPCE-2/LMS-9000', 'LMS-9000'],
    'P03_LMS-6000': ['LMS-6000'],
    'P04_EMI-9KB': ['EMI-9KB'],
    'P05_SG61000-5': ['SG61000-5'],
    'P06_ESD61000-2': ['ESD61000-2'],
    'P07_EFT61000-4': ['EFT61000-4'],
    'P08_CSS61000-11': ['CSS61000-11'],
    'P09_EMS-ISO7637': ['EMS-ISO7637', 'ISO7637'],
    'P10_LS-ISO16750': ['LS-ISO16750', 'ISO16750'],
    'P15_RFCI61000-6': ['RFCI61000-6'],
    'P16_LSHF61000': ['LSHF61000-3', 'LSHF61000'],
    'P17_LS-PA80M1G': ['LS-PA80M1G', 'PA80M1G'],
    'P18_AC-3M': ['AC-3M'],
    'P19_GTEM-2': ['GTEM-2'],
    'P11_JL-X': ['JL-X'],
    'P12_GDJS-015B': ['GDJS-015B'],
    'P13_UV-263LS': ['UV-263LS'],
    'P14_YWX': ['YWX/Q-010', 'YWX-Q-010', 'YWX'],
    'P20_ZRS-3H': ['ZRS-3H'],
}

lines = []
lines.append('%-18s %-14s %-30s %12s %12s  %s' % (
    '目标产品', 'ERP编码', 'ERP英文名', 'USD', 'RMB', '分类'))
lines.append('-' * 120)

matched = {}
for tkey, kws in TARGETS.items():
    found = []
    for it in items:
        code = g(it, 'code').upper()
        name = g(it, 'name_en')
        for kw in kws:
            if kw.upper() in code or kw.upper() in name.upper():
                found.append(it)
                break
    if not found:
        lines.append('%-18s %s' % (tkey, '未找到'))
        continue
    # 取最匹配的一条（编码完全匹配优先）
    best = None
    for it in found:
        code = g(it, 'code').upper()
        for kw in kws:
            if code == kw.upper():
                best = it
                break
        if best:
            break
    if not best:
        best = found[0]
    matched[tkey] = {
        'code': g(best, 'code'),
        'name_en': g(best, 'name_en'),
        'name_cn': g(best, 'name_cn'),
        'price_usd': g(best, 'price_usd'),
        'price_rmb': g(best, 'price_rmb'),
        'category': g(best, 'category_name'),
        'img': g(best, 'product_img'),
        'customs': g(best, 'customs'),
        'candidates': len(found),
    }
    m = matched[tkey]
    lines.append('%-18s %-14s %-30s %12s %12s  %s' % (
        tkey, m['code'][:14], m['name_en'][:30], m['price_usd'], m['price_rmb'],
        m['category'][:22]))

lines.append('')
lines.append('匹配成功: %d/20' % len(matched))
for k, v in matched.items():
    if v['candidates'] > 1:
        lines.append('  %-18s 有 %d 个候选，已取 %s' % (k, v['candidates'], v['code']))

Path(r'D:\20261126-cis-ads\erp-matched.txt').write_text('\n'.join(lines), encoding='utf-8')
json.dump(matched, open(r'D:\20261126-cis-ads\erp-matched.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('matched', len(matched), '/ 20')
