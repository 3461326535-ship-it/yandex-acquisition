import json
import os
import sys
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli


def probe(service, payload):
    status, headers, text = cli.post(service, payload)
    try:
        data = json.loads(text)
    except Exception:
        data = {'raw': text[:500]}
    return status, data


# 1. 快速链接组
st, d = probe('sitelinks', {'method': 'get', 'params': {
    'SelectionCriteria': {},
    'FieldNames': ['Id', 'Sitelinks'],
    'Page': {'Limit': 50, 'Offset': 0}}})
print('== sitelinks ==')
print('status', st)
items = (d.get('result') or {}).get('SitelinksSets') or []
print('count', len(items))
for it in items[:5]:
    print(' ', it.get('Id'), [(s.get('Title'), s.get('Href')) for s in (it.get('Sitelinks') or [])][:3])
if st >= 400:
    print('raw:', json.dumps(d, ensure_ascii=False)[:600])

# 2. 联系人名片
st2, d2 = probe('vcards', {'method': 'get', 'params': {
    'SelectionCriteria': {},
    'FieldNames': ['Id', 'CampaignId', 'Phone', 'CompanyName'],
    'Page': {'Limit': 50, 'Offset': 0}}})
print('== vcards ==')
print('status', st2)
vitems = (d2.get('result') or {}).get('VCards') or []
print('count', len(vitems))
for it in vitems[:5]:
    print(' ', it.get('Id'), it.get('CampaignId'), it.get('CompanyName'))
if st2 >= 400:
    print('raw:', json.dumps(d2, ensure_ascii=False)[:600])
