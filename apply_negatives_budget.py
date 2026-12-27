"""给 CIS 系列加否词，并调整 EMC / 光度 的周预算。

改动前把现有设置备份到 campaign-neg-budget-backup-20261211.json。
"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

BACKUP = r'D:\20261126-cis-ads\campaign-neg-budget-backup-20261211.json'

NEGATIVES = {
    # 商品 feed 系列：住宅/自制/二手类，不会采购实验室设备
    717021362: ['для дома', 'бытовая', 'своими руками', 'сыровяления', 'недорого', 'б/у', 'аренда', 'ремонт'],
    # 环境试验：同类家庭用途
    716738020: ['для дома', 'бытовая', 'своими руками', 'недорого', 'б/у', 'аренда', 'ремонт'],
    # EMC：找标准文档的人
    716738019: ['гост', 'скачать', 'реферат', 'курсовая', 'диплом', 'раздел'],
    # 光度：国产替代/科普类
    716738018: ['китайские', 'что это'],
    # 品牌：同名人物与无关商品
    716087823: ['хирург', 'видеокарта', 'батарейка', 'cr2', 'cr123'],
}

BUDGETS = {
    716738019: 30_000_000,  # EMC  $50 -> $30
    716738018: 35_000_000,  # 光度 $25 -> $35
}

ids = sorted(set(NEGATIVES) | set(BUDGETS))


def get_campaigns(fields, extra=None):
    params = {
        'SelectionCriteria': {'Ids': ids},
        'FieldNames': fields,
        'Page': {'Limit': 50},
    }
    if extra:
        params.update(extra)
    payload = {'method': 'get', 'params': params}
    body = cli.post('campaigns', payload)[2]
    return json.loads(body)['result']['Campaigns']


before = get_campaigns(
    ['Id', 'Name', 'NegativeKeywords'],
    {'TextCampaignFieldNames': ['BiddingStrategy']},
)
json.dump(before, open(BACKUP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('backup ->', BACKUP)

current_neg = {}
current_budget = {}
for c in before:
    current_neg[c['Id']] = list((c.get('NegativeKeywords') or {}).get('Items') or [])
    search = c['TextCampaign']['BiddingStrategy']['Search']
    key = [k for k in search if k != 'BiddingStrategyType'][0]
    current_budget[c['Id']] = search[key].get('WeeklySpendLimit')

# 1) 否词
for cid, add in NEGATIVES.items():
    merged = current_neg[cid] + [w for w in add if w.lower() not in {x.lower() for x in current_neg[cid]}]
    payload = {'method': 'update', 'params': {'Campaigns': [{'Id': cid, 'NegativeKeywords': {'Items': merged}}]}}
    status, _, body = cli.post('campaigns', payload)
    print('neg', cid, 'HTTP', status, body[:200])

# 2) 周预算（保持出价策略类型不变）
for cid, limit in BUDGETS.items():
    search = next(c for c in before if c['Id'] == cid)['TextCampaign']['BiddingStrategy']['Search']
    strategy = json.loads(json.dumps(search))
    key = [k for k in strategy if k != 'BiddingStrategyType'][0]
    strategy[key]['WeeklySpendLimit'] = limit
    payload = {
        'method': 'update',
        'params': {'Campaigns': [{
            'Id': cid,
            'TextCampaign': {'BiddingStrategy': {'Search': strategy}},
        }]},
    }
    status, _, body = cli.post('campaigns', payload)
    print('budget', cid, 'HTTP', status, body[:300])
