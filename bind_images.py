import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

# 图片库中能明确对应产品的：
#   LSG-1800B_B.jpg  -> P01 光度计（同系列光度计产品图）
#   IS-xMAxxP_B.jpg  -> P02/P03 积分球/光谱仪
#   GDJS-015B_1/2/3  -> P12 温湿度箱（精确对应）
#   JL-X_1/3/4       -> P11 IP防水（精确对应）
IMAGE_MAP = {
    5832353356: '005bHK6BquLGV8-07ycXHQ',   # P01 LSG-6000  <- LSG-1800B_B.jpg
    5832353357: 'IGBnbrjJULjN3--6kr553Q',   # P02 LPCE-2    <- IS-xMAxxP_B.jpg
    5832353358: 'IGBnbrjJULjN3--6kr553Q',   # P03 LMS-6000  <- IS-xMAxxP_B.jpg
    5832353371: 'sgPlcCy_Edlfgki-crH4-w',   # P11 JL-X      <- JL-X_1.jpg
    5832353372: 'apaRBoHPGVVuOUZr_iZ-VA',   # P12 GDJS-015B <- GDJS-015B_1.jpg
}

ADS = json.loads(open(r'D:\20261126-cis-ads\ads-now.json', 'rb').read().decode('utf-8-sig'))
by_group = {a['AdGroupId']: a['Id'] for a in ADS['result']['Ads']}

COPY = {
    5832353356: ('LSG-6000 — гониофотометр для LM-79. LSG-6000: цена',
                 'Измерение КСС и светового потока светильников. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/goniophotometer/lm-79-moving-detector-goniophotometer.html',
                 'gniofotometr', 1529802298),
    5832353357: ('LPCE-2 (LMS-9000) — интегрирующая сфера. LPCE-2: цена',
                 'Измерение спектра, цвета и потока LED. Подбор конфигурации и цена.',
                 'https://ru.lisungroup.com/products/integrating-sphere/high-precision-spectroradiometer-integrating-sphere-system.html',
                 'sfera-lpce2', 1529802301),
    5832353358: ('LMS-6000 — портативный спектрорадиометр. LMS-6000: цена',
                 'Измерение спектра и цвета в лаборатории и в поле. Запросите цену.',
                 'https://ru.lisungroup.com/products/integrating-sphere/portable-ccd-spectroradiometer.html',
                 'spektroradiometr', 1529802305),
    5832353371: ('JL-X — камера для испытаний IPX5/IPX6',
                 'Испытания на водонепроницаемость и пылезащиту. Подбор и расчёт цены.',
                 'https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html',
                 'ip-test-kamera', 1529801864),
    5832353372: ('GDJS-015B — камера тепла, холода и влаги',
                 'Климатические испытания материалов. Подбор объёма и расчёт стоимости.',
                 'https://ru.lisungroup.com/products/environmental-test-chamber/high-and-low-temperature-humidity-chamber.html',
                 'klimat-kamera', 1529802434),
}

for ag, img in IMAGE_MAP.items():
    ad = by_group[ag]
    title, text, href, disp, sid = COPY[ag]
    payload = {'method': 'update', 'params': {'Ads': [{
        'Id': ad,
        'TextAd': {'Title': title, 'Text': text, 'Href': href,
                   'DisplayUrlPath': disp, 'SitelinkSetId': sid,
                   'AdImageHash': img},
    }]}}
    status, headers, resp = cli.post('ads', payload)
    try:
        d = json.loads(resp)
    except Exception:
        print(ag, 'parse fail', resp[:120])
        continue
    if d.get('error'):
        print(ag, 'API', d['error'].get('error_code'), d['error'].get('error_string'))
    else:
        res = (d.get('result') or {}).get('UpdateResults') or []
        errs = res[0].get('Errors') if res else []
        print('%-12s ad=%-20s img=%-26s %s' % (ag, ad, img, 'OK' if not errs else errs))
    time.sleep(0.4)
