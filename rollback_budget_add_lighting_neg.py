"""回滚预算分配（EMC $50、光度 $25）并给光度加否词。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

BACKUP = r'D:\20261126-cis-ads\campaign-backup-20261221.json'
IDS = [716087823, 716738018, 716738019, 716738020, 716738021, 717021362]

NEW_LIGHTING_NEGATIVES = ['гониоскоп', 'спектрофотометр', 'бытовой', 'ncs', 'linshang', 'ketotek',
                          'гибкости', 'nir', 'окоф', 'ohsp', 'это', 'как', 'угломер', 'froxon']

BUDGETS = {716738019: 50_000_000, 716738018: 25_000_000}

# 取当前状态做备份
p = {'method': 'get', 'params': {
    'SelectionCriteria': {'Ids': IDS},
    'FieldNames': ['Id', 'Name', 'State', 'Status', 'NegativeKeywords'],
    'TextCampaignFieldNames': ['BiddingStrategy'], 'Page': {'Limit': 20}}}
before = json.loads(cli.post('campaigns', p)[2])['result']['Campaigns']
json.dump(before, open(BACKUP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('backup ->', BACKUP)

# 1) 预算回滚
for cid, limit in BUDGETS.items():
    cur = next(c for c in before if c['Id'] == cid)
    search = json.loads(json.dumps(cur['TextCampaign']['BiddingStrategy']['Search']))
    key = [k for k in search if k != 'BiddingStrategyType'][0]
    search[key]['WeeklySpendLimit'] = limit
    payload = {'method': 'update', 'params': {'Campaigns': [{
        'Id': cid, 'TextCampaign': {'BiddingStrategy': {'Search': search}}}]}}
    status, _, body = cli.post('campaigns', payload)
    print('budget', cid, limit / 1e6, 'HTTP', status, body[:200])

# 2) 光度否词
light = next(c for c in before if c['Id'] == 716738018)
existing = list((light.get('NegativeKeywords') or {}).get('Items') or [])
merged = existing + [w for w in NEW_LIGHTING_NEGATIVES if w.lower() not in {x.lower() for x in existing}]
payload = {'method': 'update', 'params': {'Campaigns': [{'Id': 716738018, 'NegativeKeywords': {'Items': merged}}]}}
status, _, body = cli.post('campaigns', payload)
print('negatives', status, body[:300])
