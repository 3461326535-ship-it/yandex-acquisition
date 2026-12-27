"""修正匹配：检查几个可疑项的候选，找 ISO16750 和正确的型号。"""
import json

d = json.load(open(r'D:\20261126-cis-ads\erp-products-raw.json', encoding='utf-8'))
items = d['items']


def g(o, k, idx=0):
    v = o.get(k) or []
    return (v[idx] if len(v) > idx else '') or ''


lines = []


def dump(kw, label, limit=30):
    lines.append('')
    lines.append('=== %s  (关键词 %s) ===' % (label, kw))
    n = 0
    for it in items:
        code = g(it, 'code')
        name = g(it, 'name_en')
        if kw.upper() in code.upper() or kw.upper() in name.upper():
            n += 1
            if n <= limit:
                lines.append('  %-26s %-38s USD=%-10s cat=%-24s' % (
                    code[:26], name[:38], g(it, 'price_usd'), g(it, 'category_name')[:24]))
    lines.append('  共 %d 条' % n)


dump('ISO16750', 'ISO16750')
dump('LS-ISO', 'LS-ISO 系列')
dump('JL-X', 'JL-X')
dump('PA80M1G', 'LS-PA80M1G')
dump('LPCE-2', 'LPCE-2')
dump('ISO7637', 'ISO7637')

open(r'D:\20261126-cis-ads\erp-candidates.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('written')
