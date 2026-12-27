import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

# 每个产品组：组ID -> (广告ID, 产品线落地页, 分类页, 快速链接组标题前缀)
GROUPS = [
    # (adGroupId, adId, category_url, extra_url, sitelink_prefix)
    (5832353356, 1928099727146962505,
     'https://ru.lisungroup.com/products/goniophotometer/',
     'https://ru.lisungroup.com/products/goniophotometer/lm-79-moving-detector-goniophotometer.html',
     'гониофотометр'),
    (5832353357, 1928099727146962506,
     'https://ru.lisungroup.com/products/integrating-sphere/',
     'https://ru.lisungroup.com/products/integrating-sphere/high-precision-spectroradiometer-integrating-sphere-system.html',
     'интегрирующая сфера'),
    (5832353358, 1928099727146962507,
     'https://ru.lisungroup.com/products/integrating-sphere/',
     'https://ru.lisungroup.com/products/integrating-sphere/portable-ccd-spectroradiometer.html',
     'спектрорадиометр'),
    (5832353359, 1928099727146962508,
     'https://ru.lisungroup.com/products/emi-test-system/',
     'https://ru.lisungroup.com/products/emi-test-system/emi-test-receiver.html',
     'EMI приёмник'),
    (5832353360, 1928099727146962509,
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/surge-generator.html',
     'генератор помех'),
    (5832353361, 1928099727146962510,
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/electrostatic-discharge-simulator.html',
     'ESD испытания'),
    (5832353362, 1928099727146962511,
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/eft-immunity-measurement.html',
     'EFT генератор'),
    (5832353363, 1928099727146962512,
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/voltage-dips-and-interruptions-generator.html',
     'провалы напряжения'),
    (5832353364, 1928099727146962513,
     'https://ru.lisungroup.com/products/automotive-emc-test/',
     'https://ru.lisungroup.com/products/automotive-emc-test/multifunctional-immunity-test-system-for-automotive-electronics.html',
     'испытания автоэлектроники'),
    (5832353365, 1928099727146962514,
     'https://ru.lisungroup.com/products/automotive-emc-test/',
     'https://ru.lisungroup.com/products/automotive-emc-test/iso-16750-22023-automotive-electrics-electronics-testing-system.html',
     'ISO 16750 стенд'),
    (5832353366, 1928099727146962515,
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/',
     'https://ru.lisungroup.com/products/emi-and-emc-test-system/rf-conducted-immunity-test-system.html',
     'кондуктивные помехи'),
    (5832353367, 1928099727146962516,
     'https://ru.lisungroup.com/products/emi-test-system/',
     'https://ru.lisungroup.com/products/emi-test-system/harmonics-and-flicker-analyzer.html',
     'анализ гармоник'),
    (5832353368, 1928099727146962517,
     'https://ru.lisungroup.com/products/automotive-emc-test/',
     'https://ru.lisungroup.com/products/automotive-emc-test/emc-rf-power-amplifier.html',
     'усилитель ЭМС'),
    (5832353369, 1928099727146962518,
     'https://ru.lisungroup.com/products/emi-test-system/',
     'https://ru.lisungroup.com/products/emi-test-system/3m-anechoic-chamber.html',
     'безэховая камера'),
    (5832353370, 1928099727146962519,
     'https://ru.lisungroup.com/products/emi-test-system/',
     'https://ru.lisungroup.com/products/emi-test-system/gtem-cell-chamber.html',
     'GTEM камера'),
    (5832353371, 1928099727146962520,
     'https://ru.lisungroup.com/products/ip-waterproof-dustproof/',
     'https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html',
     'камера IPX'),
    (5832353372, 1928099727146962521,
     'https://ru.lisungroup.com/products/environmental-test-chamber/',
     'https://ru.lisungroup.com/products/environmental-test-chamber/high-and-low-temperature-humidity-chamber.html',
     'климатическая камера'),
    (5832353373, 1928099727146962522,
     'https://ru.lisungroup.com/products/weathering-corrosion-test/',
     'https://ru.lisungroup.com/products/weathering-corrosion-test/uv-aging-test-chamber.html',
     'УФ камера'),
    (5832353374, 1928099727146962523,
     'https://ru.lisungroup.com/products/weathering-corrosion-test/',
     'https://ru.lisungroup.com/products/weathering-corrosion-test/salt-spray-test-machine.html',
     'камера соляного тумана'),
    (5832353375, 1928099727146962524,
     'https://ru.lisungroup.com/products/flame-fire-resistance-test/',
     'https://ru.lisungroup.com/products/flame-fire-resistance-test/glow-wire-test-apparatus.html',
     'испытание проволокой'),
]

CATALOG = 'https://ru.lisungroup.com/products/'
CONTACT = 'https://ru.lisungroup.com/contact-us.html'

results = []


def add_sitelinks(adgroup_id, prefix, category_url, product_url):
    links = [
        {'Title': ('Каталог: ' + prefix)[:30], 'Href': category_url},
        {'Title': 'Модели и цены', 'Href': product_url},
        {'Title': 'Вся продукция', 'Href': CATALOG},
        {'Title': 'Связаться', 'Href': CONTACT},
    ]
    payload = {'method': 'add', 'params': {'SitelinksSets': [{'Sitelinks': links}]}}
    status, headers, text = cli.post('sitelinks', payload)
    try:
        d = json.loads(text)
    except Exception:
        return None, 'parse error: ' + text[:200]
    if d.get('error'):
        return None, 'API %s: %s' % (d['error'].get('error_code'), d['error'].get('error_string'))
    res = (d.get('result') or {}).get('AddResults') or []
    if not res:
        return None, 'no result: ' + text[:200]
    if res[0].get('Errors'):
        return None, json.dumps(res[0]['Errors'], ensure_ascii=False)
    return res[0]['Id'], None


def attach(ad_id, sitelink_set_id, title, text, href, display_path):
    payload = {'method': 'update', 'params': {'Ads': [{
        'Id': ad_id,
        'TextAd': {
            'Title': title,
            'Text': text,
            'Href': href,
            'DisplayUrlPath': display_path,
            'SitelinkSetId': sitelink_set_id,
        },
    }]}}
    status, headers, resp = cli.post('ads', payload)
    try:
        d = json.loads(resp)
    except Exception:
        return 'parse error: ' + resp[:200]
    if d.get('error'):
        return 'API %s: %s' % (d['error'].get('error_code'), d['error'].get('error_string'))
    res = (d.get('result') or {}).get('UpdateResults') or []
    if not res:
        return 'no result'
    if res[0].get('Errors'):
        return json.dumps(res[0]['Errors'], ensure_ascii=False)
    return None


# 现有的标题/正文/落地页（从 ads-now 里抄，只加快速链接和显示路径）
AD_COPY = {
    5832353356: ('LSG-6000 — гониофотометр для LM-79. LSG-6000: цена',
                 'Измерение КСС и светового потока светильников. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/goniophotometer/lm-79-moving-detector-goniophotometer.html',
                 'gniofotometr'),
    5832353357: ('LPCE-2 (LMS-9000) — интегрирующая сфера. LPCE-2: цена',
                 'Измерение спектра, цвета и потока LED. Подбор конфигурации и цена.',
                 'https://ru.lisungroup.com/products/integrating-sphere/high-precision-spectroradiometer-integrating-sphere-system.html',
                 'sfera-lpce2'),
    5832353358: ('LMS-6000 — портативный спектрорадиометр. LMS-6000: цена',
                 'Измерение спектра и цвета в лаборатории и в поле. Запросите цену.',
                 'https://ru.lisungroup.com/products/integrating-sphere/portable-ccd-spectroradiometer.html',
                 'spektroradiometr'),
    5832353359: ('EMI-9KB — приёмник электромагнитных помех. EMI-9KB: цена',
                 'Измерение помех для испытаний ЭМС. Подбор конфигурации и расчёт цены.',
                 'https://ru.lisungroup.com/products/emi-test-system/emi-test-receiver.html',
                 'emi-priemnik'),
    5832353360: ('SG61000-5 — генератор импульсных помех IEC 61000-4-5',
                 'Испытания на устойчивость к перенапряжениям. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/surge-generator.html',
                 'surge-generator'),
    5832353361: ('ESD61000-2 — генератор разрядов ESD. ESD61000-2: цена',
                 'Имитатор электростатического разряда для ЭМС. Цена и комплектация.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/electrostatic-discharge-simulator.html',
                 'esd-generator'),
    5832353362: ('EFT61000-4 — генератор наносекундных помех',
                 'Испытания импульсными помехами по IEC 61000-4-4. Подбор модели.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/eft-immunity-measurement.html',
                 'eft-generator'),
    5832353363: ('CSS61000-11 — провалы и прерывания напряжения',
                 'Имитация провалов напряжения по IEC 61000-4-11. Подбор и стоимость.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/voltage-dips-and-interruptions-generator.html',
                 'provaly-napryazheniya'),
    5832353364: ('ISO 7637-2 — испытания автоэлектроники. ISO 7637-2: цена',
                 'Генератор импульсных помех для бортовой сети. Конфигурация и цена.',
                 'https://ru.lisungroup.com/products/automotive-emc-test/multifunctional-immunity-test-system-for-automotive-electronics.html',
                 'iso-7637-2'),
    5832353365: ('ISO 16750-2 — стенд автоэлектроники. ISO 16750-2: цена',
                 'Испытания электрических систем автомобиля. Подбор и стоимость.',
                 'https://ru.lisungroup.com/products/automotive-emc-test/iso-16750-22023-automotive-electrics-electronics-testing-system.html',
                 'iso-16750-2'),
    5832353366: ('RFCI61000-6 — система кондуктивных помех',
                 'Испытания на устойчивость к РЧ-помехам. Конфигурация под стандарт.',
                 'https://ru.lisungroup.com/products/emi-and-emc-test-system/rf-conducted-immunity-test-system.html',
                 'rf-conducted'),
    5832353367: ('LSHF61000-3 — анализ гармоник и фликера',
                 'Измерение гармоник и фликера по IEC 61000-3-2. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/emi-test-system/harmonics-and-flicker-analyzer.html',
                 'garmoniki-fliker'),
    5832353368: ('LS-PA80M1G-300W — усилитель для ЭМС. Усилитель ЭМС: цена',
                 'Широкополосный усилитель мощности для испытаний. Подбор и цена.',
                 'https://ru.lisungroup.com/products/automotive-emc-test/emc-rf-power-amplifier.html',
                 'usilitel-ems'),
    5832353369: ('AC-3M — полубезэховая камера для ЭМС',
                 'Проект 3-метровой камеры для испытаний. Комплектация и сроки.',
                 'https://ru.lisungroup.com/products/emi-test-system/3m-anechoic-chamber.html',
                 'bezehovaya-kamera'),
    5832353370: ('GTEM-2 — камера для ЭМС-испытаний. GTEM-2: цена',
                 'Компактная GTEM-камера для излучений и устойчивости. Подбор и цена.',
                 'https://ru.lisungroup.com/products/emi-test-system/gtem-cell-chamber.html',
                 'gtem-kamera'),
    5832353371: ('JL-X — камера для испытаний IPX5/IPX6',
                 'Испытания на водонепроницаемость и пылезащиту. Подбор и расчёт цены.',
                 'https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html',
                 'ip-test-kamera'),
    5832353372: ('GDJS-015B — камера тепла, холода и влаги',
                 'Климатические испытания материалов. Подбор объёма и расчёт стоимости.',
                 'https://ru.lisungroup.com/products/environmental-test-chamber/high-and-low-temperature-humidity-chamber.html',
                 'klimaticheskaya-kamera'),
    5832353373: ('UV-263LS — камера УФ-старения материалов. UV-263LS: цена',
                 'Ускоренные испытания на светостойкость. Подбор модели и цена.',
                 'https://ru.lisungroup.com/products/weathering-corrosion-test/uv-aging-test-chamber.html',
                 'uf-kamera'),
    5832353374: ('YWX/Q-010 — камера соляного тумана. YWX/Q-010: цена',
                 'Испытания на коррозионную стойкость покрытий. Подбор и стоимость.',
                 'https://ru.lisungroup.com/products/weathering-corrosion-test/salt-spray-test-machine.html',
                 'solyanoy-tuman'),
    5832353375: ('ZRS-3H — испытание раскалённой проволокой. ZRS-3H: цена',
                 'Проверка огнестойкости материалов и изделий. Подбор прибора и цена.',
                 'https://ru.lisungroup.com/products/flame-fire-resistance-test/glow-wire-test-apparatus.html',
                 'glow-wire'),
}

for adgroup_id, ad_id, cat_url, prod_url, prefix in GROUPS:
    if adgroup_id == 5832353371:
        # JL-X 已经配好
        results.append((adgroup_id, ad_id, 'SKIP (already done)', 1529801864))
        continue
    sid, err = add_sitelinks(adgroup_id, prefix, cat_url, prod_url)
    if err:
        results.append((adgroup_id, ad_id, 'SITELINK FAIL: ' + err, None))
        continue
    title, text, href, disp = AD_COPY[adgroup_id]
    aerr = attach(ad_id, sid, title, text, href, disp)
    results.append((adgroup_id, ad_id, 'OK' if not aerr else 'AD FAIL: ' + aerr, sid))
    time.sleep(0.4)

print('\n=== RESULTS ===')
okc = 0
for ag, ad, st, sid in results:
    if st == 'OK' or st.startswith('SKIP'):
        okc += 1
    print('%-12s %-20s %-18s %s' % (ag, ad, str(sid), st))
print('success/total: %d/%d' % (okc, len(results)))

json.dump([{'adGroupId': a, 'adId': b, 'status': c, 'sitelinkSetId': s} for a, b, c, s in results],
          open(r'D:\20261126-cis-ads\enrich-result.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
