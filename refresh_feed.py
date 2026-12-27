"""触发 Yandex 重新抓取 feed，并等待解析结果。"""
import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

FID = 4184466

# 用 update 重新提交地址，触发重抓
st, h, t = cli.post('feeds', {'method': 'update', 'params': {'Feeds': [{
    'Id': FID,
    'UrlFeed': {'Url': 'https://demo.lisungroup.cn/yandex-feed.xml', 'RemoveUtmTags': 'NO'},
}]}})
d = json.loads(t)
print('update HTTP', st)
print(json.dumps(d, ensure_ascii=False)[:400])

# 轮询状态
for i in range(12):
    time.sleep(8)
    st2, h2, t2 = cli.post('feeds', {'method': 'get', 'params': {
        'SelectionCriteria': {'Ids': [FID]},
        'FieldNames': ['Id', 'Name', 'Status', 'NumberOfItems', 'NumberOfListings', 'UpdatedAt'],
        'UrlFeedFieldNames': ['Url'],
        'Page': {'Limit': 5, 'Offset': 0},
    }})
    d2 = json.loads(t2)
    items = (d2.get('result') or {}).get('Feeds') or []
    if items:
        f = items[0]
        print('poll %d: status=%s items=%s listings=%s updated=%s' % (
            i + 1, f.get('Status'), f.get('NumberOfItems'),
            f.get('NumberOfListings'), f.get('UpdatedAt')))
        if f.get('Status') == 'DONE':
            break
