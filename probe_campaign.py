"""探查 UNIFIED_CAMPAIGN 的创建要求，试建草稿看需要哪些字段。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

# 1. 先试最小 UNIFIED_CAMPAIGN
out.append('=== 试建 UNIFIED_CAMPAIGN（最小字段）===')
try:
    st, h, t = cli.post('campaigns', {'method': 'add', 'params': {'Campaigns': [{
        'Name': 'PROBE_UNIFIED_DELETE_ME',
        'StartDate': '2026-12-04',
        'UnifiedCampaign': {
            'BiddingStrategy': {
                'Search': {'BiddingStrategyType': 'SERVING_OFF'},
                'Network': {'BiddingStrategyType': 'SERVING_OFF'},
            },
        },
    }]}})
    d = json.loads(t)
    out.append('HTTP %s' % st)
    out.append(json.dumps(d, ensure_ascii=False)[:800])
except Exception as e:
    out.append('EXC %s' % str(e)[:150])

# 2. 试 DYNAMIC_TEXT_CAMPAIGN
out.append('')
out.append('=== 试建 DYNAMIC_TEXT_CAMPAIGN（最小字段）===')
try:
    st, h, t = cli.post('campaigns', {'method': 'add', 'params': {'Campaigns': [{
        'Name': 'PROBE_DYN_DELETE_ME',
        'StartDate': '2026-12-04',
        'DynamicTextCampaign': {
            'BiddingStrategy': {
                'Search': {'BiddingStrategyType': 'SERVING_OFF'},
                'Network': {'BiddingStrategyType': 'SERVING_OFF'},
            },
        },
    }]}})
    d = json.loads(t)
    out.append('HTTP %s' % st)
    out.append(json.dumps(d, ensure_ascii=False)[:800])
except Exception as e:
    out.append('EXC %s' % str(e)[:150])

open(r'D:\20261126-cis-ads\probe-campaign.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
