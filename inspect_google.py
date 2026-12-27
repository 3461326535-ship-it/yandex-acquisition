import csv
from pathlib import Path

files = [
    r'D:\Downloads\广告系列报告.csv',
    r'D:\Downloads\广告组报告.csv',
    r'D:\Downloads\搜索关键字报告.csv',
    r'D:\Downloads\否定关键字报告.csv',
]

out = []
for f in files:
    p = Path(f)
    out.append('=' * 80)
    out.append('FILE: %s  exists=%s size=%s' % (p.name, p.exists(), p.stat().st_size if p.exists() else 0))
    if not p.exists():
        out.append('')
        continue
    enc = None
    for c in ('utf-8-sig', 'utf-8', 'gb18030', 'utf-16'):
        try:
            with p.open('r', encoding=c, newline='') as fh:
                rows = list(csv.reader(fh))
            enc = c
            break
        except Exception:
            continue
    out.append('encoding=%s rows=%d' % (enc, len(rows)))
    if rows:
        out.append('HEADER: %s' % rows[0])
        for r in rows[1:4]:
            out.append('SAMPLE: %s' % r)
    out.append('')

Path(r'D:\20261126-cis-ads\google-inventory.txt').write_text('\n'.join(out), encoding='utf-8')
print('written')
