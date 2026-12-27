"""探查 Yandex feed 的字段要求与 BusinessType 枚举。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# 1. 试探 BusinessType 取值
out.append('=' * 80)
out.append('1. feeds.add 试探 BusinessType')
out.append('=' * 80)
for bt in ('RETAIL', 'OTHER', 'EDUCATION', 'HOTELS', 'REAL_ESTATE', 'AUTOMOTIVE'):
    try:
        st, h, t = cli.post('feeds', {'method': 'add', 'params': {'Feeds': [{
            'Name': 'probe_' + bt,
            'BusinessType': bt,
            'SourceType': 'URL',
            'Url': 'https://ru.lisungroup.com/yandex-feed.xml',
        }]}})
        d = json.loads(t)
        if d.get('error'):
            out.append('  %-14s ERR %s | %s' % (
                bt, d['error'].get('error_code'), str(d['error'].get('error_detail'))[:120]))
        else:
            out.append('  %-14s OK → %s' % (bt, json.dumps(d.get('result'), ensure_ascii=False)[:200]))
    except Exception as e:
        out.append('  %-14s EXC %s' % (bt, str(e)[:100]))

open(r'D:\20261126-cis-ads\feed-bt.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
