"""对比三种筛选下的转化归属，确认那10次转化到底是谁的。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
KEY = {681410336: 'tel_click', 681410312: 'wpform_submit', 681410285: 'email_click',
       681410371: 'chat_online', 307786483: 'fill_contact'}
metrics = ','.join('ym:s:goal%sreaches' % g for g in KEY)


def get(filt, label):
    p = {'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
         'metrics': metrics, 'limit': 1}
    if filt:
        p['filters'] = filt
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(p, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read().decode('utf-8'))
    t = d.get('totals', [0] * len(KEY))
    vals = [int(float(x)) for x in t]
    return label, vals, sum(vals)


CASES = [
    (None, '全部来源'),
    ("ym:s:lastTrafficSource=='ad'", 'Ad traffic（含Google）'),
    ("ym:s:lastDirectClickOrderName!=''", '仅 Yandex Direct'),
    ("ym:s:lastAdvEngine=='Google Ads'", '仅 Google Ads'),
    ("ym:s:lastTrafficSource=='organic'", '自然搜索'),
    ("ym:s:lastTrafficSource=='direct'", '直接访问'),
]

out = []
out.append('%-30s %s' % ('筛选', ' '.join('%-12s' % n for n in KEY.values()) + '  合计'))
for filt, label in CASES:
    try:
        lb, vals, tot = get(filt, label)
        out.append('%-30s %s  %d' % (lb, ' '.join('%-12s' % v for v in vals), tot))
    except Exception as e:
        out.append('%-30s ERR %s' % (label, str(e)[:80]))

open(r'D:\20261126-cis-ads\conv-attribution.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
