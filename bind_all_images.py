"""把已上传的图片 hash 绑定到 20 条产品广告。"""
import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

up = json.load(open(r'D:\20261126-cis-ads\image-upload.json', encoding='utf-8'))
HASH = {u['adGroupId']: u['hash'] for u in up if u['status'] == 'OK'}

# 广告原文案（保持不动，只加 AdImageHash）
COPY = {
    5832353356: ('LSG-6000 — гониофотометр для LM-79. LSG-6000: цена',
                 'Измерение КСС и светового потока светильников. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/goniophotometer/lm-79-moving-detector-goniophotometer.html',
                 'gniofotometr', 1529802298, 1928099727146962505),
    5832353357: ('LPCE-2 (LMS-9000) — интегрирующая сфера. LPCE-2: цена',
                 'Измерение спектра, цвета и потока LED. Подбор конфигурации и цена.',
                 'https://ru.lisungroup.com/products/integrating-sphere/high-precision-spectroradiometer-integrating-sphere-system.html',
                 'sfera-lpce2', 1529802301, 1928099727146962506),
    5832353358: ('LMS-6000 — портативный спектрорадиометр. LMS-6000: цена',
                 'Измерение спектра и цвета в лаборатории и в поле. Запросите цену.',
                 'https://ru.lisungroup.com/products/integrating-sphere/portable-ccd-spectroradiometer.html',
                 'spektroradiometr', 1529802305, 1928099727146962507),
    5832353359: ('EMI-9KB — приёмник электромагнитных помех. EMI-9KB: цена',
                 'Измерение помех для испытаний ЭМС. Подбор конфигурации и расчёт цены.',
                 'https://ru.lisungroup.com/products/emi-test-system/emi-test-receiver.html',
                 'emi-priemnik', 1529802309, 1928099727146962508),
    5832353360: ('SG61000-5 — генератор импульсных помех IEC 61000-4-5',
                 'Испытания на устойчивость к перенапряжениям. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/surge-generator.html',
                 'surge-generator', 1529802313, 1928099727146962509),
    5832353361: ('ESD61000-2 — генератор разрядов ESD. ESD61000-2: цена',
                 'Имитатор электростатического разряда для ЭМС. Цена и комплектация.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/electrostatic-discharge-simulator.html',
                 'esd-generator', 1529802319, 1928099727146962510),
    5832353362: ('EFT61000-4 — генератор наносекундных помех',
                 'Испытания импульсными помехами по IEC 61000-4-4. Подбор модели.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/eft-immunity-measurement.html',
                 'eft-generator', 1529802325, 1928099727146962511),
    5832353363: ('CSS61000-11 — провалы и прерывания напряжения',
                 'Имитация провалов напряжения по IEC 61000-4-11. Подбор и стоимость.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/voltage-dips-and-interruptions-generator.html',
                 'provaly-napr', 1529802331, 1928099727146962512),
    5832353364: ('ISO 7637-2 — испытания автоэлектроники. ISO 7637-2: цена',
                 'Генератор импульсных помех для бортовой сети. Конфигурация и цена.',
                 'https://ru.lisungroup.com/products/automotive-emc-test/multifunctional-immunity-test-system-for-automotive-electronics.html',
                 'iso-7637-2', 1529802333, 1928099727146962513),
    5832353365: ('ISO 16750-2 — стенд автоэлектроники. ISO 16750-2: цена',
                 'Испытания электрических систем автомобиля. Подбор и стоимость.',
                 'https://ru.lisungroup.com/products/automotive-emc-test/iso-16750-22023-automotive-electrics-electronics-testing-system.html',
                 'iso-16750-2', 1529802336, 1928099727146962514),
    5832353366: ('RFCI61000-6 — система кондуктивных помех',
                 'Испытания на устойчивость к РЧ-помехам. Конфигурация под стандарт.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/rf-conducted-immunity-test-system.html',
                 'rf-conducted', 1529802416, 1928099727146962515),
    5832353367: ('LSHF61000-3 — анализ гармоник и фликера',
                 'Измерение гармоник и фликера по IEC 61000-3-2. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/emi-test-system/harmonics-and-flicker-analyzer.html',
                 'garmoniki-fliker', 1529802420, 1928099727146962516),
    5832353368: ('LS-PA80M1G-300W — усилитель для ЭМС. Усилитель ЭМС: цена',
                 'Широкополосный усилитель мощности для испытаний. Подбор и цена.',
                 'https://ru.lisungroup.com/products/automotive-emc-test/emc-rf-power-amplifier.html',
                 'usilitel-ems', 1529802425, 1928099727146962517),
    5832353369: ('AC-3M — полубезэховая камера для ЭМС',
                 'Проект 3-метровой камеры для испытаний. Комплектация и сроки.',
                 'https://ru.lisungroup.com/products/emi-test-system/3m-anechoic-chamber.html',
                 'bezehovaya-kamera', 1529802427, 1928099727146962518),
    5832353370: ('GTEM-2 — камера для ЭМС-испытаний. GTEM-2: цена',
                 'Компактная GTEM-камера для излучений и устойчивости. Подбор и цена.',
                 'https://ru.lisungroup.com/products/emi-test-system/gtem-cell-chamber.html',
                 'gtem-kamera', 1529802431, 1928099727146962519),
    5832353371: ('JL-X — камера для испытаний IPX5/IPX6',
                 'Испытания на водонепроницаемость и пылезащиту. Подбор и расчёт цены.',
                 'https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html',
                 'ip-test-kamera', 1529801864, 1928099727146962520),
    5832353372: ('GDJS-015B — камера тепла, холода и влаги',
                 'Климатические испытания материалов. Подбор объёма и расчёт стоимости.',
                 'https://ru.lisungroup.com/products/environmental-test-chamber/high-and-low-temperature-humidity-chamber.html',
                 'klimat-kamera', 1529802434, 1928099727146962521),
    5832353373: ('UV-263LS — камера УФ-старения материалов. UV-263LS: цена',
                 'Ускоренные испытания на светостойкость. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/weathering-corrosion-test/uv-aging-test-chamber.html',
                 'uf-kamera', 1529802437, 1928099727146962522),
    5832353374: ('YWX/Q-010 — камера соляного тумана. YWX/Q-010: цена',
                 'Испытания на коррозионную стойкость покрытий. Подбор и стоимость.',
                 'https://ru.lisungroup.com/products/weathering-corrosion-test/salt-spray-test-machine.html',
                 'solyanoy-tuman', 1529802518, 1928099727146962523),
    5832353375: ('ZRS-3H — испытание раскалённой проволокой. ZRS-3H: цена',
                 'Проверка огнестойкости материалов и изделий. Подбор прибора и цена.',
                 'https://ru.lisungroup.com/products/flame-fire-resistance-test/glow-wire-test-apparatus.html',
                 'glow-wire', 1529802524, 1928099727146962524),
}

fails = []
for ag, (title, text, href, disp, sid, ad) in COPY.items():
    img = HASH.get(ag)
    if not img:
        fails.append((ag, 'no hash'))
        continue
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
        fails.append((ag, 'parse'))
        continue
    if d.get('error'):
        fails.append((ag, 'API %s' % d['error'].get('error_code')))
        print(ag, 'API ERR', d['error'].get('error_string'))
        continue
    res = (d.get('result') or {}).get('UpdateResults') or []
    if res and res[0].get('Errors'):
        fails.append((ag, json.dumps(res[0]['Errors'], ensure_ascii=False)))
        print(ag, 'ERR', res[0]['Errors'])
    time.sleep(0.35)

print('\nfailed:', len(fails))
for f in fails:
    print('  ', f)
