"""正确结构注册 feed：UrlFeed 是对象。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

FEED_URL = 'https://demo.lisungroup.cn/yandex-feed.xml'

payload = {'method': 'add', 'params': {'Feeds': [{
    'Name': 'LISUN CIS products 2026-12',
    'BusinessType': 'OTHER',
    'SourceType': 'URL',
    'UrlFeed': {
        'Url': FEED_URL,
        'RemoveUtmTags': 'NO',
    },
}]}}

st, h, t = cli.post('feeds', payload)
print('HTTP', st)
d = json.loads(t)
if d.get('error'):
    print('ERR', json.dumps(d['error'], ensure_ascii=False)[:600])
else:
    print(json.dumps(d.get('result'), ensure_ascii=False, indent=1))

open(r'D:\20261126-cis-ads\feed-register2.txt', 'w', encoding='utf-8').write(
    'HTTP %s\n%s' % (st, t[:2000]))
