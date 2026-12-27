"""把选定的 20 张产品图上传到 Yandex 广告素材库（adimages.add）。"""
import base64
import json
import os
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

BASE = r'Z:\lisun_nkYyc'

# adGroupId -> (型号, 文件名)
PICK = {
    5832353356: ('LSG-6000', 'LSG-6000_1.jpg'),
    5832353357: ('LPCE-2', 'LPCE-2_1.jpg'),
    5832353358: ('LMS-6000', 'LMS-6000_1.jpg'),
    5832353359: ('EMI-9KB', 'EMI-9KB_1.jpg'),
    5832353360: ('SG61000-5', 'SG61000-5_1.jpg'),
    5832353361: ('ESD61000-2', 'ESD61000-2_1.jpg'),
    5832353362: ('EFT61000-4', 'EFT61000-4_1.jpg'),
    5832353363: ('CSS61000-11', 'CSS61000-11_1.jpg'),
    5832353364: ('EMS-ISO7637', 'EMS-ISO7637_1.jpg'),
    5832353365: ('LS-ISO16750', 'LS-ISO16750.jpg'),
    5832353366: ('RFCI61000-6', 'RFCI61000-6_1.jpg'),
    5832353367: ('LSHF61000-3-2', 'LSHF61000-3-2_1.jpg'),
    5832353368: ('LS-PA80M1G', 'LS-PA80M1G-300W_1.jpg'),
    5832353369: ('AC-3M', 'AC-3M_1.jpg'),
    5832353370: ('GTEM-2', 'GTEM-2_1.jpg'),
    5832353371: ('JL-X', 'JL-X_1.jpg'),
    5832353372: ('GDJS-015B', 'GDJS-015B_1.jpg'),
    5832353373: ('UV-263LS', 'UV-263LS_1.jpg'),
    5832353374: ('YWX', 'YWX_1.jpg'),
    5832353375: ('ZRS-3H', 'ZRS-3H_1.jpg'),
}

results = []
for ag, (model, fn) in PICK.items():
    path = os.path.join(BASE, fn)
    if not os.path.exists(path):
        results.append((ag, model, fn, None, 'FILE MISSING'))
        print(ag, model, 'FILE MISSING')
        continue
    with open(path, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode('ascii')
    payload = {'method': 'add', 'params': {'AdImages': [{
        'ImageData': b64,
        'Name': '%s_%s' % (model, 'ad'),
    }]}}
    status, headers, text = cli.post('adimages', payload)
    try:
        d = json.loads(text)
    except Exception:
        results.append((ag, model, fn, None, 'parse: ' + text[:100]))
        print(ag, model, 'parse fail')
        continue
    if d.get('error'):
        msg = 'API %s: %s' % (d['error'].get('error_code'), d['error'].get('error_string'))
        results.append((ag, model, fn, None, msg))
        print(ag, model, msg)
    else:
        res = (d.get('result') or {}).get('AddResults') or []
        if not res:
            results.append((ag, model, fn, None, 'no result'))
            print(ag, model, 'no result')
        elif res[0].get('Errors'):
            msg = json.dumps(res[0]['Errors'], ensure_ascii=False)
            results.append((ag, model, fn, None, msg))
            print(ag, model, msg)
        else:
            h = res[0].get('AdImageHash')
            results.append((ag, model, fn, h, 'OK'))
            print('%-12s %-16s %-28s %s' % (ag, model, fn, h))
    time.sleep(0.35)

json.dump([{'adGroupId': a, 'model': m, 'file': f, 'hash': h, 'status': s}
           for a, m, f, h, s in results],
          open(r'D:\20261126-cis-ads\image-upload.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
ok = sum(1 for r in results if r[4] == 'OK')
print('\nuploaded %d/%d' % (ok, len(results)))
