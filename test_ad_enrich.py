import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

AD = 1928099727146962520  # JL-X, group 5832353371

payload = {
    "method": "update",
    "params": {"Ads": [{
        "Id": AD,
        "TextAd": {
            "Title": "JL-X — камера для испытаний IPX5/IPX6",
            "Title2": "Камера IPX: цена и срок",
            "Text": "Испытания на водонепроницаемость и пылезащиту. Подбор и расчёт цены.",
            "Href": "https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html",
            "DisplayUrlPath": "ip-test-kamera",
        },
    }]},
}

status, headers, text = cli.post("ads", payload)
print("HTTP", status)
print(text[:1500])
