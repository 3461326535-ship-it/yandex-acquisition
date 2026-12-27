"""按维度分组获取质量指标，避免筛选器语法问题。"""
import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'


def m(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


out = []
MET = 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds,ym:s:pageDepth'

# 按 adv engine 分组，一次拿到两者
out.append('=== 按广告系统分组（11-26 ~ 12-03）===')
out.append('%-28s %6s %8s %8s %7s' % ('广告系统', '会话', '跳出%', '时长s', '页深'))
try:
    d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
           'metrics': MET, 'dimensions': 'ym:s:lastAdvEngine', 'limit': 20})
    for row in d.get('data', []):
        nm = row['dimensions'][0].get('name', '?')
        v = row['metrics']
        out.append('%-28s %6d %8.1f %8d %7.2f' % (
            nm[:28], int(float(v[0])), float(v[1]), int(float(v[2])), float(v[3])))
except Exception as e:
    out.append('ERR %s' % str(e)[:150])

out.append('')
# 按 Yandex Direct 系列分组看质量
out.append('=== Yandex Direct 按系列质量 ===')
out.append('%-32s %6s %8s %8s %7s' % ('系列', '会话', '跳出%', '时长s', '页深'))
try:
    d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
           'metrics': MET, 'dimensions': 'ym:s:lastDirectClickOrderName',
           'filters': "ym:s:lastDirectClickOrderName!=''", 'limit': 20})
    for row in d.get('data', []):
        nm = row['dimensions'][0].get('name', '?')
        v = row['metrics']
        out.append('%-32s %6d %8.1f %8d %7.2f' % (
            nm[:32], int(float(v[0])), float(v[1]), int(float(v[2])), float(v[3])))
except Exception as e:
    out.append('ERR %s' % str(e)[:150])

out.append('')
# Yandex Direct 落地页
out.append('=== Yandex Direct 落地页（全部）===')
out.append('%-56s %5s %7s %6s' % ('路径', '会话', '跳出%', '时长s'))
try:
    d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
           'metrics': 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds',
           'dimensions': 'ym:s:startURLPath',
           'filters': "ym:s:lastDirectClickOrderName!=''",
           'sort': '-ym:s:visits', 'limit': 20})
    for row in d.get('data', []):
        v = row['metrics']
        out.append('%-56s %5d %7.1f %6d' % (
            row['dimensions'][0].get('name', '')[:56],
            int(float(v[0])), float(v[1]), int(float(v[2]))))
except Exception as e:
    out.append('ERR %s' % str(e)[:150])

out.append('')
out.append('=== Google Ads 落地页（全部）===')
out.append('%-56s %5s %7s %6s' % ('路径', '会话', '跳出%', '时长s'))
try:
    d = m({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-03',
           'metrics': 'ym:s:visits,ym:s:bounceRate,ym:s:avgVisitDurationSeconds',
           'dimensions': 'ym:s:startURLPath',
           'filters': "ym:s:lastAdvEngine=='Google Ads'",
           'sort': '-ym:s:visits', 'limit': 15})
    for row in d.get('data', []):
        v = row['metrics']
        out.append('%-56s %5d %7.1f %6d' % (
            row['dimensions'][0].get('name', '')[:56],
            int(float(v[0])), float(v[1]), int(float(v[2]))))
except Exception as e:
    out.append('ERR %s' % str(e)[:150])

open(r'D:\20261126-cis-ads\quality4.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
