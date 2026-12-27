import json
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'


def metrica(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


GOALS = [
    (307786483, 'Автоцель填联系方式'),
    (681410120, 'wpform_submission'),
    (681410312, 'wpform_submit'),
    (681410336, 'tel_click'),
    (681410285, 'email_click'),
    (681410371, 'chat_online'),
    (322126957, 'Контактная форма'),
    (230265219, 'Все телефоны'),
]

out = []
out.append('=== 广告流量(Ad traffic) 各目标转化 11-26~12-02 ===')
out.append('%-22s %8s' % ('目标', '转化数'))
total_conv = 0
for gid, gname in GOALS:
    params = {
        'ids': COUNTER,
        'date1': '2026-11-26',
        'date2': '2026-12-02',
        'metrics': 'ym:s:goal%sreaches' % gid,
        'filters': "ym:s:lastSignTrafficSource=='ad'",
        'limit': 1,
    }
    try:
        d = metrica(params)
        v = (d.get('totals') or [0])[0]
        out.append('%-22s %8.0f' % (gname, v))
        total_conv += int(v)
    except Exception as e:
        out.append('%-22s ERR %s' % (gname, str(e)[:40]))
out.append('')
out.append('广告流量转化总计: %d' % total_conv)
out.append('')

# 广告流量 vs 全部流量转化对比
out.append('=== 全部来源 vs 广告来源 对比 ===')
for gid, gname in GOALS[:4]:
    try:
        da = metrica({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-02',
                      'metrics': 'ym:s:goal%sreaches' % gid, 'limit': 1})
        allv = (da.get('totals') or [0])[0]
        d2 = metrica({'ids': COUNTER, 'date1': '2026-11-26', 'date2': '2026-12-02',
                      'metrics': 'ym:s:goal%sreaches' % gid,
                      'filters': "ym:s:lastSignTrafficSource=='ad'", 'limit': 1})
        adv = (d2.get('totals') or [0])[0]
        out.append('%-22s 全部=%3.0f  广告=%3.0f' % (gname, allv, adv))
    except Exception as e:
        out.append('%-22s ERR' % gname)

open(r'D:\20261126-cis-ads\metrica-conv.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
