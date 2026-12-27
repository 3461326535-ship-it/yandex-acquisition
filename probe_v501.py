"""试 API v501 查 feed 条目明细。"""
import json
import sys
import urllib.request
import urllib.error

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
out = []

# v501 的 feeditems 服务
for ver in ('v501', 'v5'):
    for svc in ('feeditems', 'feeds'):
        url = 'https://api.direct.yandex.com/json/%s/%s' % (ver, svc)
        payload = {'method': 'get', 'params': {
            'SelectionCriteria': {'FeedIds': [4039059]} if svc == 'feeditems' else {'Ids': [4039059]},
            'FieldNames': ['FeedId', 'OfferId', 'Url'] if svc == 'feeditems' else ['Id', 'Name'],
            'Page': {'Limit': 5, 'Offset': 0},
        }}
        body = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=body, method='POST',
                                     headers={'Authorization': 'Bearer ' + TOKEN,
                                              'Content-Type': 'application/json',
                                              'Accept-Language': 'en'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                txt = r.read().decode('utf-8', 'replace')
                out.append('%s/%s → HTTP %s %s' % (ver, svc, r.status, txt[:400]))
        except urllib.error.HTTPError as e:
            out.append('%s/%s → HTTP %s %s' % (ver, svc, e.code,
                                               e.read().decode('utf-8', 'replace')[:300]))
        except Exception as e:
            out.append('%s/%s → EXC %s' % (ver, svc, str(e)[:120]))

open(r'D:\20261126-cis-ads\v501-probe.txt', 'w', encoding='utf-8').write('\n\n'.join(out))
print('\n\n'.join(out))
