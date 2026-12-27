"""按 Goals 参数重算转化，验证 Direct 是否按关键目标统计。"""
import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

GOALS = ['681410336', '681410312', '681410285', '681410371', '307786483']


def run(goals, label):
    params = {
        'SelectionCriteria': {'DateFrom': '2026-11-26', 'DateTo': '2026-12-02'},
        'FieldNames': ['CampaignName', 'Clicks', 'Cost', 'Conversions'],
        'ReportName': 'goalcheck_' + label + '_' + str(int(time.time())),
        'ReportType': 'CAMPAIGN_PERFORMANCE_REPORT',
        'DateRangeType': 'CUSTOM_DATE',
        'Format': 'TSV',
        'IncludeVAT': 'NO',
        'IncludeDiscount': 'NO',
    }
    if goals:
        params['Goals'] = goals
    extra = {'skipReportSummary': 'true', 'returnMoneyInMicros': 'false'}
    for attempt in range(8):
        status, headers, text = cli.post('reports', {'params': params}, extra)
        if status == 200:
            return text
        retry = cli.get_header(headers, 'retryIn') or '3'
        time.sleep(int(float(retry)) + 1)
    return None


out = []
for goals, label in ((None, 'nogols'), (GOALS, 'withgoals')):
    text = run(goals, label)
    out.append('=== %s (Goals=%s) ===' % (label, 'YES' if goals else 'NO'))
    if not text:
        out.append('  FAILED')
        continue
    lines = [l for l in text.splitlines() if l.strip()]
    for l in lines:
        out.append('  ' + l)
    out.append('')

open(r'D:\20261126-cis-ads\goals-test.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
