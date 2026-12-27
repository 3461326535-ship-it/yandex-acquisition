"""分批查询全部17个目标（每次最多10个 Goals）。"""
import json
import sys
import time

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

NAMES = {
    '307786483': '自动-填联系方式', '321590895': '联系我们(url)', '322126957': '联系表单(button)',
    '230265219': '所有电话(phone)', '321675597': '产品页表单(button)', '328615827': '提交表单(url)',
    '328615871': 'SalesHK邮件', '328615872': 'SalesSH邮件', '328615873': 'SalesDE邮件',
    '328615874': 'Sales邮件', '329102185': '自动-点邮件', '338957614': '自动-发联系方式',
    '681410120': 'wpform_submission', '681410285': 'email_click', '681410312': 'wpform_submit',
    '681410336': 'tel_click', '681410371': 'chat_online',
}

BATCHES = [
    ['307786483', '321590895', '322126957', '230265219', '321675597',
     '328615827', '328615871', '328615872', '328615873', '328615874'],
    ['329102185', '338957614', '681410120', '681410285', '681410312',
     '681410336', '681410371'],
]

ALL_DATES = [('2026-11-01', '2026-11-15'), ('2026-11-16', '2026-11-30'), ('2026-12-01', '2026-12-02')]


def run(goals, dfrom, dto, label):
    params = {
        'SelectionCriteria': {'DateFrom': dfrom, 'DateTo': dto},
        'FieldNames': ['CampaignName', 'Clicks', 'Conversions'],
        'Goals': goals,
        'ReportName': 'b_' + label + '_' + str(int(time.time() * 1000))[-8:],
        'ReportType': 'CAMPAIGN_PERFORMANCE_REPORT',
        'DateRangeType': 'CUSTOM_DATE',
        'Format': 'TSV',
        'IncludeVAT': 'NO',
        'IncludeDiscount': 'NO',
    }
    extra = {'skipReportSummary': 'true', 'returnMoneyInMicros': 'false'}
    for _ in range(10):
        status, headers, text = cli.post('reports', {'params': params}, extra)
        if status == 200:
            return text
        if status == 400:
            return 'ERR:' + text[:300]
        time.sleep(int(float(cli.get_header(headers, 'retryIn') or '3')) + 1)
    return None


out = []
hits = {}
for bi, goals in enumerate(BATCHES):
    for dfrom, dto in ALL_DATES:
        label = 'b%d_%s' % (bi, dfrom)
        text = run(goals, dfrom, dto, label)
        out.append('=== batch%d %s ~ %s ===' % (bi, dfrom, dto))
        if not text or text.startswith('ERR'):
            out.append('  FAIL ' + (text or 'no data')[:200])
            continue
        lines = [l for l in text.splitlines() if l.strip()]
        hdr = lines[1].split('\t')
        found = 0
        for l in lines[2:]:
            f = l.split('\t')
            for i, col in enumerate(hdr):
                if col.startswith('Conversions_'):
                    gid = col.split('_')[1]
                    v = f[i] if i < len(f) else '--'
                    if v not in ('--', '', '0'):
                        out.append('  HIT %-32s %-18s %s' % (f[0], NAMES.get(gid, gid), v))
                        hits[gid] = hits.get(gid, 0) + float(v)
                        found += 1
        if not found:
            out.append('  全部 --')
        out.append('')

out.append('')
out.append('=== 全部命中汇总 ===')
if hits:
    for gid, v in sorted(hits.items(), key=lambda x: -x[1]):
        out.append('  %-20s %s' % (NAMES.get(gid, gid), v))
else:
    out.append('  无任何目标有 Direct 归因转化')

open(r'D:\20261126-cis-ads\allgoals-batched.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done')
