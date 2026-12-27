"""给光度系列再补一批长尾词（按产品组，去重后提交）。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

CAMPAIGN = 716738018
NEW = {
    5832353356: [  # LSG-6000 分布光度计
        'гониофотометр lm 79 цена',
        'гониофотометр для светодиодных ламп',
        'распределение силы света светильника',
        'измерение силы света светодиодов',
        'гониофотометр ies',
        'фотометрический гониометр цена',
        'гониофотометр для ламп',
        'тест lm 79',
    ],
    5832353357: [  # LPCE-2 积分球
        'интегрирующая сфера для измерения светового потока лампы',
        'система измерения светового потока светодиодов',
        'измерение светового потока лампы',
        'спектрорадиометр для измерения cri',
        'интегрирующая сфера со спектрорадиометром',
        'измерение цветовых координат светодиодов',
        'тест lm 80',
        'установка для измерения светового потока',
    ],
    5832353358: [  # LMS-6000 便携光谱辐射计
        'портативный спектрорадиометр для светодиодов',
        'спектрорадиометр для led ламп',
        'прибор для измерения спектра светодиодов',
        'спектрометр для измерения света',
        'портативный колориметр для led',
    ],
}

rows = json.loads(cli.post('keywords', {
    'method': 'get',
    'params': {'SelectionCriteria': {'CampaignIds': [CAMPAIGN]}, 'FieldNames': ['Id', 'Keyword'], 'Page': {'Limit': 1000}},
})[2])['result']['Keywords']
existing = {r['Keyword'].strip().lower() for r in rows}

items = []
for gid, words in NEW.items():
    for w in words:
        if w.lower() in existing:
            continue
        items.append({'AdGroupId': gid, 'Keyword': w})

print('to add', len(items))
if items:
    status, _, body = cli.post('keywords', {'method': 'add', 'params': {'Keywords': items}})
    result = json.loads(body).get('result', {}).get('AddResults', [])
    ok = [r for r in result if not r.get('Errors')]
    bad = [r for r in result if r.get('Errors')]
    print('HTTP', status, 'ok', len(ok), 'errors', len(bad))
    for b in bad[:5]:
        print(' err', b)
