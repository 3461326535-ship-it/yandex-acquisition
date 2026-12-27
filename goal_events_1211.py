"""列出 12-11~12-13 期间 Metrica 记录的目标达成（含来源系列）。"""
import csv
import io
import json
import re
import sys
import urllib.request

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli  # noqa: E402

REQ = 65611048
BASE = 'https://api-metrika.yandex.net/management/v1/counter/45633777/logrequest/%d' % REQ
HEAD = {'Authorization': 'OAuth ' + cli.resolve_token()}

status = json.load(urllib.request.urlopen(urllib.request.Request(BASE, headers=HEAD), timeout=30))['log_request']['status']
print('status', status)
if status != 'processed':
    sys.exit(0)

raw = urllib.request.urlopen(urllib.request.Request(BASE + '/part/0/download', headers=HEAD), timeout=120).read().decode('utf-8')
rows = list(csv.DictReader(io.StringIO(raw), delimiter='\t'))
print('visits', len(rows))

NAMES = {
    681410120: 'wpform_submission',
    681410312: 'wpform_submission_submit',
    681410336: 'tel_click',
    681410285: 'email_click',
    681410371: 'chat_online',
    307786483: 'авто:контакты',
    321590895: 'contact-us 页面',
    322126957: 'кнопка формы',
    338957614: 'авто:отправлены контакты',
    321675597: 'форма стр. продукта',
}

for row in rows:
    ids = [int(x) for x in re.findall(r'\d+', row['ym:s:goalsID'] or '')]
    times = re.findall(r'\d{4}-\d\d-\d\d \d\d:\d\d:\d\d', row['ym:s:goalsDateTime'] or '')
    hits = [(g, t) for g, t in zip(ids, times) if g in NAMES]
    if not hits:
        continue
    if not any(t[:10] in ('2026-12-11', '2026-12-12') for _, t in hits):
        continue
    print('---')
    print('engine=%s campaign=%s client=%s' % (row['ym:s:lastAdvEngine'], row['ym:s:lastDirectClickOrder'], row['ym:s:clientID']))
    print('start', row['ym:s:dateTime'], 'url', (row['ym:s:startURL'] or '')[:90])
    for g, t in hits:
        print('   ', t, NAMES[g])
