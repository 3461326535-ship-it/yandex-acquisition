"""探查 feeds.add 的完整字段结构。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

CASES = [
    ('only Name', {'Name': 'probe1'}),
    ('Name+BusinessType', {'Name': 'probe2', 'BusinessType': 'OTHER'}),
    ('Name+BusinessType+SourceType', {'Name': 'probe3', 'BusinessType': 'OTHER', 'SourceType': 'URL'}),
    ('with FileUrl', {'Name': 'probe4', 'BusinessType': 'OTHER', 'FileUrl': 'https://ru.lisungroup.com/feed.xml'}),
    ('with FeedUrl', {'Name': 'probe5', 'BusinessType': 'OTHER', 'FeedUrl': 'https://ru.lisungroup.com/feed.xml'}),
]

for label, item in CASES:
    try:
        st, h, t = cli.post('feeds', {'method': 'add', 'params': {'Feeds': [item]}})
        d = json.loads(t)
        if d.get('error'):
            out.append('%-34s ERR %s | %s' % (
                label, d['error'].get('error_code'),
                str(d['error'].get('error_detail'))[:150]))
        else:
            out.append('%-34s OK → %s' % (label, json.dumps(d.get('result'), ensure_ascii=False)[:200]))
    except Exception as e:
        out.append('%-34s EXC %s' % (label, str(e)[:100]))

open(r'D:\20261126-cis-ads\feed-fields.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
