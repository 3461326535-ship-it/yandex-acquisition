"""把 ADS 系列打开 yclid 自动标记（ADD_METRICA_TAG=YES）。

只改 Settings 里这一项，其它选项按 2026-12-10 读取到的值原样回写。
"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

BACKUP = r'D:\20261126-cis-ads\campaign-settings-backup-20261210.json'
TARGETS = [716738018, 716738019, 717021362]

campaigns = {c['Id']: c for c in json.load(open(BACKUP, encoding='utf-8'))}

for cid in TARGETS:
    settings = [dict(s) for s in campaigns[cid]['TextCampaign']['Settings']]
    for s in settings:
        if s['Option'] == 'ADD_METRICA_TAG':
            s['Value'] = 'YES'
    payload = {
        'method': 'update',
        'params': {
            'Campaigns': [{
                'Id': cid,
                'TextCampaign': {'Settings': settings},
            }],
        },
    }
    status, _, body = cli.post('campaigns', payload)
    data = json.loads(body)
    results = data.get('result', {}).get('UpdateResults', [])
    warn = data.get('result', {}).get('UpdateResults', [{}])[0].get('Warnings') if results else None
    print(cid, 'HTTP', status, json.dumps(results, ensure_ascii=False)[:400], 'warn' if warn else '')
