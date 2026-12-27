import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

# 探查 Direct 侧与转化相关的服务
for svc in ('goals', 'conversiontrackers', 'conversions', 'criterions'):
    try:
        status, headers, text = cli.post(svc, {'method': 'get', 'params': {
            'SelectionCriteria': {},
            'FieldNames': [],
            'Page': {'Limit': 10, 'Offset': 0},
        }})
        print('== %s == HTTP %s' % (svc, status))
        print(text[:400])
        print()
    except SystemExit as e:
        print('== %s == EXIT %s' % (svc, e))
    except Exception as e:
        print('== %s == EXC %s' % (svc, str(e)[:150]))
