"""查旧 feed 4039059 的信息。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

st, h, t = cli.post('feeds', {'method': 'get', 'params': {
    'SelectionCriteria': {'Ids': [4039059, 4184466]},
    'FieldNames': ['Id', 'Name', 'BusinessType', 'SourceType', 'Status',
                   'NumberOfItems', 'NumberOfListings', 'UpdatedAt', 'CampaignIds',
                   'TitleAndTextSources'],
    'UrlFeedFieldNames': ['Url', 'RemoveUtmTags'],
    'Page': {'Limit': 10, 'Offset': 0},
}})
d = json.loads(t)
if d.get('error'):
    print('ERR', json.dumps(d['error'], ensure_ascii=False)[:500])
else:
    for f in (d.get('result') or {}).get('Feeds') or []:
        print(json.dumps(f, ensure_ascii=False, indent=1))
        print('-' * 60)
