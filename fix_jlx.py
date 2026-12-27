import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

AD = 1928099727146962520
SITELINK_SET = 1529801864

# 合并后标题 45 字符，保留完整语义。
title = "JL-X — камера для испытаний IPX5/IPX6"

payload = {
    "method": "update",
    "params": {"Ads": [{
        "Id": AD,
        "TextAd": {
            "Title": title,
            "Text": "Испытания на водонепроницаемость и пылезащиту. Подбор и расчёт цены.",
            "Href": "https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html",
            "DisplayUrlPath": "ip-test-kamera",
            "SitelinkSetId": SITELINK_SET,
        },
    }]},
}

print('title len', len(title))
status, headers, text = cli.post("ads", payload)
print("HTTP", status)
print(text[:900])
