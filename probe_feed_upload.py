"""确认 feeds.add 是否支持直接传内容（而非 UrlFeed），以及 UrlFeed 的格式要求。"""
import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

out = []

CASES = [
    ('UrlFeed only', {'Name': 'p1', 'BusinessType': 'OTHER', 'SourceType': 'URL',
                      'UrlFeed': 'https://ru.lisungroup.com/yandex-feed.xml'}),
    ('with Content base64', {'Name': 'p2', 'BusinessType': 'OTHER', 'SourceType': 'FILE',
                             'Content': 'PD94bWwgdmVyc2lvbj0iMS4wIj8+'}),
    ('SourceType=FILE+UrlFeed', {'Name': 'p3', 'BusinessType': 'OTHER', 'SourceType': 'FILE',
                                 'UrlFeed': 'https://ru.lisungroup.com/yandex-feed.xml'}),
]

for label, item in CASES:
    try:
        st, h, t = cli.post('feeds', {'method': 'add', 'params': {'Feeds': [item]}})
        d = json.loads(t)
        if d.get('error'):
            out.append('%-24s ERR %s | %s' % (label, d['error'].get('error_code'),
                                              str(d['error'].get('error_detail'))[:200]))
        else:
            out.append('%-24s OK → %s' % (label, json.dumps(d.get('result'), ensure_ascii=False)[:250]))
    except Exception as e:
        out.append('%-24s EXC %s' % (label, str(e)[:100]))

# 查 SourceType 枚举
out.append('')
out.append('=== SourceType 枚举探测 ===')
for src in ('URL', 'FILE', 'YML', 'XML', 'UPLOAD'):
    try:
        st, h, t = cli.post('feeds', {'method': 'add', 'params': {'Feeds': [{
            'Name': 'st_' + src, 'BusinessType': 'OTHER', 'SourceType': src,
            'UrlFeed': 'https://ru.lisungroup.com/yandex-feed.xml'}]}})
        d = json.loads(t)
        if d.get('error'):
            out.append('  %-8s ERR %s' % (src, str(d['error'].get('error_detail'))[:160]))
        else:
            out.append('  %-8s OK → %s' % (src, json.dumps(d.get('result'), ensure_ascii=False)[:200]))
    except Exception as e:
        out.append('  %-8s EXC' % src)

open(r'D:\20261126-cis-ads\feed-upload-probe.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
