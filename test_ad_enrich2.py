import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

AD = 1928099727146962520
SITELINK_SET = 1529801864

# Title + Title2 总长必须 <= 56。JL-X 这个产品重新配比。
title = "JL-X — камера IPX5/IPX6"
title2 = "Испытания на влагу"

print('title len', len(title), '| title2 len', len(title2), '| sum', len(title) + len(title2))

payload = {
    "method": "update",
    "params": {"Ads": [{
        "Id": AD,
        "TextAd": {
            "Title": title,
            "Title2": title2,
            "Text": "Испытания на водонепроницаемость и пылезащиту. Подбор и расчёт цены.",
            "Href": "https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html",
            "DisplayUrlPath": "ip-test-kamera",
            "SitelinkSetId": SITELINK_SET,
        },
    }]},
}

status, headers, text = cli.post("ads", payload)
print("HTTP", status)
print(text[:1200])
