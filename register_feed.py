"""在 Yandex Direct 注册 feed。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

FEED_URL = 'https://demo.lisungroup.cn/yandex-feed.xml'

out = []
for bt in ('OTHER', 'RETAIL'):
    try:
        st, h, t = cli.post('feeds', {'method': 'add', 'params': {'Feeds': [{
            'Name': 'LISUN CIS products 2026-12',
            'BusinessType': bt,
            'SourceType': 'URL',
            'UrlFeed': FEED_URL,
        }]}})
        d = json.loads(t)
        if d.get('error'):
            out.append('%-8s ERR %s | %s' % (bt, d['error'].get('error_code'),
                                             str(d['error'].get('error_detail'))[:250]))
        else:
            out.append('%-8s OK → %s' % (bt, json.dumps(d.get('result'), ensure_ascii=False)[:300]))
            break
    except Exception as e:
        out.append('%-8s EXC %s' % (bt, str(e)[:120]))

open(r'D:\20261126-cis-ads\feed-register.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))
