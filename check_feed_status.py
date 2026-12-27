"""查询 feed 处理状态与解析出的商品数。"""
import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

FID = 4184466
for attempt in range(10):
    st, h, t = cli.post('feeds', {'method': 'get', 'params': {
        'SelectionCriteria': {'Ids': [FID]},
        'FieldNames': ['Id', 'Name', 'BusinessType', 'SourceType', 'Status',
                       'NumberOfItems', 'NumberOfListings', 'UpdatedAt'],
        'UrlFeedFieldNames': ['Url', 'RemoveUtmTags'],
        'Page': {'Limit': 10, 'Offset': 0},
    }})
    d = json.loads(t)
    if d.get('error'):
        print('ERR', json.dumps(d['error'], ensure_ascii=False)[:400])
        break
    items = (d.get('result') or {}).get('Feeds') or []
    if items:
        f = items[0]
        print('attempt %d:' % (attempt + 1))
        print(json.dumps(f, ensure_ascii=False, indent=1))
        if f.get('Status') not in ('PROCESSING', 'NEW'):
            break
    else:
        print('attempt %d: no data' % (attempt + 1))
    time.sleep(6)
