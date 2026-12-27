"""Read-only Yandex Direct snapshot; all HTTP calls via yandex-acquisition/scripts/cli.py."""
import datetime
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'yandex-acquisition' / 'scripts'))
import cli

calls = [
    ('campaign', 'campaigns', {'method': 'get', 'params': {
        'SelectionCriteria': {'Ids': [717021362]},
        'FieldNames': ['Id', 'Name', 'Type', 'Status', 'State', 'StartDate'],
        'TextCampaignFieldNames': ['BiddingStrategy', 'Settings'],
        'Page': {'Limit': 10, 'Offset': 0}}}),
    ('feed', 'feeds', {'method': 'get', 'params': {
        'SelectionCriteria': {'Ids': [4184466, 4039059]},
        'FieldNames': ['Id', 'Name', 'BusinessType', 'SourceType', 'Status', 'NumberOfItems', 'NumberOfListings', 'UpdatedAt', 'FilterSchema'],
        'UrlFeedFieldNames': ['Url', 'RemoveUtmTags'],
        'Page': {'Limit': 10, 'Offset': 0}}}),
    ('adgroups', 'adgroups', {'method': 'get', 'params': {
        'SelectionCriteria': {'CampaignIds': [717021362]},
        'FieldNames': ['Id', 'CampaignId', 'Name', 'Status', 'ServingStatus', 'Type', 'RegionIds'],
        'Page': {'Limit': 1000, 'Offset': 0}}}),
    ('ads', 'ads', {'method': 'get', 'params': {
        'SelectionCriteria': {'CampaignIds': [717021362]},
        'FieldNames': ['Id', 'CampaignId', 'AdGroupId', 'Status', 'State', 'Type'],
        'Page': {'Limit': 1000, 'Offset': 0}}}),
]
result = {'queriedAtLocal': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
          'campaignId': 717021362, 'readOnly': True, 'calls': {}}
for label, service, payload in calls:
    status, headers, text = cli.post(service, payload)
    datum = json.loads(text)
    result['calls'][label] = {'service': service, 'method': 'get', 'request': payload,
        'httpStatus': status, 'requestId': cli.get_header(headers, 'RequestId'),
        'Units': cli.get_header(headers, 'Units'), 'response': datum}
    print(f'{label}: HTTP {status}, Units {cli.get_header(headers,"Units")}', file=sys.stderr)
    if status != 200 or 'error' in datum:
        break
path = Path(__file__).parent / 'readonly_lisun_717021362_20261206.json'
path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(path)
