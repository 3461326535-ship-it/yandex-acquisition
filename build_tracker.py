"""汇总生成 Yandex 周报追踪表（xlsx）。"""
import json
import sys
import urllib.parse
import urllib.request
from collections import defaultdict

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'

# ---------- 1. 按日按系列 ----------
raw = open(r'D:\20261126-cis-ads\rpt-final-daily.tsv', encoding='utf-8-sig').read()
lines = [l for l in raw.splitlines() if l.strip()]
hdr = lines[1].split('\t')
rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:]]

byday = defaultdict(lambda: {'impr': 0, 'clicks': 0, 'cost': 0.0})
bycamp = defaultdict(lambda: {'impr': 0, 'clicks': 0, 'cost': 0.0})
for r in rows:
    d = r['Date']
    byday[d]['impr'] += int(r['Impressions'])
    byday[d]['clicks'] += int(r['Clicks'])
    byday[d]['cost'] += float(r['Cost'])
    c = r['CampaignName']
    bycamp[c]['impr'] += int(r['Impressions'])
    bycamp[c]['clicks'] += int(r['Clicks'])
    bycamp[c]['cost'] += float(r['Cost'])

# ---------- 2. Metrica 会话与转化 ----------
KEY = {681410336: 'tel_click', 681410312: 'wpform_submit', 681410285: 'email_click',
       681410371: 'chat_online', 307786483: 'fill_contact'}


def metrica(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


# 按日：广告会话 + 关键目标转化
metrics = 'ym:s:visits,' + ','.join('ym:s:goal%sreaches' % g for g in KEY)
d = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
             'metrics': metrics, 'dimensions': 'ym:s:date',
             'filters': "ym:s:lastTrafficSource=='ad'", 'sort': 'ym:s:date', 'limit': 100})

bydate_metrica = {}
for row in d.get('data', []):
    dt = row['dimensions'][0].get('name', '')
    vals = row['metrics']
    bydate_metrica[dt] = {
        'sessions': int(float(vals[0])),
        'conv': {list(KEY.values())[i]: int(float(vals[i + 1])) for i in range(len(KEY))},
        'conv_total': sum(int(float(v)) for v in vals[1:]),
    }

# ---------- 3. 按系列 Metrica 会话 ----------
d2 = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
              'metrics': 'ym:s:visits', 'dimensions': 'ym:s:lastDirectClickOrderName',
              'limit': 30})
bycamp_metrica = {}
for row in d2.get('data', []):
    name = row['dimensions'][0].get('name', '')
    bycamp_metrica[name] = int(float(row['metrics'][0]))

# ---------- 4. 输出 xlsx ----------
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = Workbook()
HDR_FILL = PatternFill('solid', fgColor='1F4E79')
HDR_FONT = Font(bold=True, color='FFFFFF', size=11)
THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_header(ws, row=1, ncols=10):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HDR_FILL
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = BORDER


def autowidth(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


# ===== Sheet1 每日趋势 =====
ws = wb.active
ws.title = '每日趋势'
ws.append(['日期', '展现', '点击', 'CTR%', '花费$', '均价$',
           '广告会话', '点击→会话%', '转化互动', '会话→转化%'])
style_header(ws, 1, 10)
for dt in sorted(byday):
    v = byday[dt]
    m = bydate_metrica.get(dt, {'sessions': 0, 'conv_total': 0})
    ctr = (v['clicks'] / v['impr'] * 100) if v['impr'] else 0
    cpc = (v['cost'] / v['clicks']) if v['clicks'] else 0
    rate_click = (m['sessions'] / v['clicks'] * 100) if v['clicks'] else 0
    rate_conv = (m['conv_total'] / m['sessions'] * 100) if m['sessions'] else 0
    ws.append([dt, v['impr'], v['clicks'], round(ctr, 2), round(v['cost'], 2),
               round(cpc, 2) if cpc else '--', m['sessions'],
               round(rate_click, 1) if v['clicks'] else '--',
               m['conv_total'], round(rate_conv, 1) if m['sessions'] else '--'])
autowidth(ws, [12, 9, 9, 9, 11, 10, 11, 14, 12, 13])

# ===== Sheet2 系列表现 =====
ws2 = wb.create_sheet('系列表现')
ws2.append(['系列', '展现', '点击', '花费$', '占比%', 'CTR%', '均价$',
            '广告会话', '每会话成本$', '转化互动', '每转化成本$'])
style_header(ws2, 1, 11)
tot_cost = sum(v['cost'] for v in bycamp.values())
for name, v in sorted(bycamp.items(), key=lambda x: -x[1]['cost']):
    if v['impr'] == 0:
        continue
    ctr = (v['clicks'] / v['impr'] * 100) if v['impr'] else 0
    cpc = (v['cost'] / v['clicks']) if v['clicks'] else 0
    sess = bycamp_metrica.get(name, 0)
    cps = (v['cost'] / sess) if sess else 0
    # 该系列转化：Metrica 按系列的转化没单独取，这里留空由用户看总计
    ws2.append([name, v['impr'], v['clicks'], round(v['cost'], 2),
                round(v['cost'] / tot_cost * 100, 1) if tot_cost else 0,
                round(ctr, 2), round(cpc, 2) if cpc else '--',
                sess, round(cps, 2) if sess else '--', '', ''])
autowidth(ws2, [32, 9, 9, 11, 9, 9, 10, 11, 14, 11, 13])

# ===== Sheet3 转化明细 =====
ws3 = wb.create_sheet('转化明细')
ws3.append(['转化目标', '说明', '广告归因转化数', '全部来源转化数'])
style_header(ws3, 1, 4)

d3 = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
              'metrics': ','.join('ym:s:goal%sreaches' % g for g in KEY), 'limit': 1})
d4 = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
              'metrics': ','.join('ym:s:goal%sreaches' % g for g in KEY),
              'filters': "ym:s:lastTrafficSource=='ad'", 'limit': 1})
allt = d3.get('totals', [0] * len(KEY))
advt = d4.get('totals', [0] * len(KEY))
DESC = {'tel_click': '点击电话号码', 'wpform_submit': '表单提交',
        'email_click': '点击邮箱', 'chat_online': '在线聊天',
        'fill_contact': '自动目标：填写联系方式'}
for i, (gid, nm) in enumerate(KEY.items()):
    ws3.append([nm, DESC.get(nm, ''), int(float(advt[i])), int(float(allt[i]))])
ws3.append(['合计', '', sum(int(float(x)) for x in advt), sum(int(float(x)) for x in allt)])
autowidth(ws3, [20, 26, 16, 16])

# ===== Sheet4 账户设置 =====
ws4 = wb.create_sheet('账户设置')
ws4.append(['项目', '当前值', '说明'])
style_header(ws4, 1, 3)
settings = [
    ('系列数', '4 个产品系列 + 1 品牌系列', 'Lighting/EMC/Environmental/Electrical Safety + Brand'),
    ('周预算合计', '$120', 'L&P $25 / EMC $50 / Env $25 / Elec $10 / Brand $10'),
    ('日均预算', '约 $17', '$120 ÷ 7'),
    ('竞价策略', 'WB_MAXIMUM_CLICKS', '每周预算内尽可能获得点击，不追转化'),
    ('覆盖率', '20 个产品 / 23 个筛选后小类', '按实际售卖产品，不照搬官网目录'),
    ('地区', '10 个 CIS 国家', 'RU/BY/KZ/UZ/AZ/AM/GE/KG/MD/TJ'),
    ('否定词', '各组 22–49 条', '已做 4 轮清理'),
    ('关键词总数', '212 个（3 个暂停）', '从 88 个扩充而来'),
    ('素材完整度', '20/20', '图片+快速链接+显示路径+标题+正文'),
    ('Metrica 计数器', '45633777', '已绑定 5 个系列'),
    ('关键目标', '5 个（is_favorite=1）', 'tel_click/wpform/email/chat/填联系方式'),
]
for s in settings:
    ws4.append(list(s))
autowidth(ws4, [18, 30, 46])

# ===== Sheet5 下周观察清单 =====
ws5 = wb.create_sheet('下周观察')
ws5.append(['观察项', '当前基线', '目标', '判断标准'])
style_header(ws5, 1, 4)
watch = [
    ('垃圾流量占比', '13%（12-01~02）', '< 5%', '看搜索词报告，非相关展现是否继续下降'),
    ('Direct 转化显示', '0（关键目标刚标记）', '> 0', '关键目标标记后新转化能否被 Direct 记录'),
    ('点击→会话率', '53%（11-26~12-02）', '> 75%', '低于 50% 说明落地页或 WAF 有问题'),
    ('日均花费', '$17（已跑满 $120/周）', '维持', '超出说明需要调预算或否定词不够'),
    ('单次转化互动成本', '约 $4.8（$48÷10）', '< $5', '超过说明流量质量下降'),
    ('CTR', '5.4%', '> 5%', '下降说明广告文案或匹配度出问题'),
    ('新增询盘', '日均 0.5–1', '日均 1+', '对比 Google 日均 10 个，目标占 10%'),
]
for w in watch:
    ws5.append(list(w))
autowidth(ws5, [20, 26, 18, 50])

wb.save(r'D:\20261126-cis-ads\yandex-cis-weekly-tracker.xlsx')
print('saved')
