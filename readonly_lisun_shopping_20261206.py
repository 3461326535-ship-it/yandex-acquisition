"""Read-only v501 shopping ads through cli.post; capture binding and filters."""
import datetime
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'yandex-acquisition' / 'scripts'))
import cli
cli.BASE = 'https://api.direct.yandex.com/json/v501/'
payload = {'method':'get','params':{
    'SelectionCriteria':{'CampaignIds':[717021362]},
    'FieldNames':['Id','CampaignId','AdGroupId','Type','Status','State'],
    'ShoppingAdFieldNames':['FeedId','GenerationScopes','FeedFilterConditions','FeedProcessingStatus','ListingFeedFilterConditions'],
    'Page':{'Limit':1000,'Offset':0}}}
status, headers, text = cli.post('ads', payload)
try:
    response = json.loads(text)
except json.JSONDecodeError:
    response = {'nonJsonResponsePrefix': text[:500]}
record = {'queriedAtLocal':datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
          'apiBase':'v501','method':'get','request':payload,'httpStatus':status,
          'requestId':cli.get_header(headers,'RequestId'),'Units':cli.get_header(headers,'Units'),
          'response':response}
path = Path(__file__).parent / 'readonly_lisun_shopping_20261206.json'
path.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{path}\nHTTP {status}, Units {record["Units"]}')
