import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

# Yandex 组合广告图片通过 AdImage 资产库管理，先看有没有现成图片
status, headers, text = cli.post('adimages', {'method': 'get', 'params': {
    'SelectionCriteria': {},
    'FieldNames': ['AdImageHash'],
    'Page': {'Limit': 100, 'Offset': 0},
}})
print('== adimages status', status)
try:
    d = json.loads(text)
except Exception:
    print(text[:500])
    sys.exit()
if d.get('error'):
    print('ERR', json.dumps(d['error'], ensure_ascii=False))
else:
    imgs = (d.get('result') or {}).get('AdImages') or []
    print('images found:', len(imgs))
    for i in imgs[:10]:
        print(' ', i)
