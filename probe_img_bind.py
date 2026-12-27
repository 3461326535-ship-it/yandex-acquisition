import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

AD = 1928099727146962505  # P01 LSG-6000
HASH = '005bHK6BquLGV8-07ycXHQ'  # LSG-1800B_B.jpg

variants = [
    ('TextAd.AdImageHash', {
        'Id': AD,
        'TextAd': {
            'Title': 'LSG-6000 — гониофотометр для LM-79. LSG-6000: цена',
            'Text': 'Измерение КСС и светового потока светильников. Подбор модели и цена.',
            'Href': 'https://ru.lisungroup.com/products/goniophotometer/lm-79-moving-detector-goniophotometer.html',
            'DisplayUrlPath': 'gniofotometr',
            'SitelinkSetId': 1529802298,
            'AdImageHash': HASH,
        },
    }),
]

for name, item in variants:
    print('--- trying', name)
    status, headers, text = cli.post('ads', {'method': 'update', 'params': {'Ads': [item]}})
    print('HTTP', status)
    print(text[:700])
