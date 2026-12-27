import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

# (adGroupId, adId, sitelinkSetId, title, text, href, displayPath<=20)
FIX = [
    (5832353361, 1928099727146962510, 1529802319,
     'ESD61000-2 — генератор разрядов ESD. ESD61000-2: цена',
     'Имитатор электростатического разряда для ЭМС. Цена и комплектация.',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/electrostatic-discharge-simulator.html',
     'esd-generator'),
    (5832353363, 1928099727146962512, 1529802331,
     'CSS61000-11 — провалы и прерывания напряжения',
     'Имитация провалов напряжения по IEC 61000-4-11. Подбор и стоимость.',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/voltage-dips-and-interruptions-generator.html',
     'provaly-napr'),
    (5832353372, 1928099727146962521, 1529802434,
     'GDJS-015B — камера тепла, холода и влаги',
     'Климатические испытания материалов. Подбор объёма и расчёт стоимости.',
     'https://ru.lisungroup.com/products/environmental-test-chamber/high-and-low-temperature-humidity-chamber.html',
     'klimat-kamera'),
]

for attempt in range(3):
    pending = []
    for ag, ad, sid, title, text, href, disp in FIX:
        assert len(disp) <= 20, (disp, len(disp))
        payload = {'method': 'update', 'params': {'Ads': [{
            'Id': ad,
            'TextAd': {'Title': title, 'Text': text, 'Href': href,
                       'DisplayUrlPath': disp, 'SitelinkSetId': sid},
        }]}}
        status, headers, resp = cli.post('ads', payload)
        try:
            d = json.loads(resp)
        except Exception:
            pending.append((ag, ad, 'parse: ' + resp[:100]))
            continue
        if d.get('error'):
            pending.append((ag, ad, 'API %s: %s' % (d['error'].get('error_code'), d['error'].get('error_string'))))
            continue
        res = (d.get('result') or {}).get('UpdateResults') or []
        if not res:
            pending.append((ag, ad, 'no result'))
        elif res[0].get('Errors'):
            pending.append((ag, ad, json.dumps(res[0]['Errors'], ensure_ascii=False)))
        else:
            print('OK  %-12s %-20s %s' % (ag, ad, disp))
        time.sleep(0.5)
    if not pending:
        break
    print('--- retry, pending %d ---' % len(pending))
    for p in pending:
        print('   ', p)
    FIX = [f for f in FIX if f[1] in {p[1] for p in pending}]
    time.sleep(2)
