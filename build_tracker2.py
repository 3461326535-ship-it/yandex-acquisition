"""生成修正后的 Yandex CIS 周报追踪表。数据口径：仅 Yandex Direct 归因。"""
import json
import sys
import urllib.parse
import urllib.request
from collections import defaultdict

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli

TOKEN = cli.resolve_token()
COUNTER = '45633777'
DIRECT = "ym:s:lastDirectClickOrderName!=''"

KEY = {681410336: 'tel_click', 681410312: 'wpform_submit', 681410285: 'email_click',
       681410371: 'chat_online', 307786483: 'fill_contact'}
DESC = {'tel_click': '点击电话号码', 'wpform_submit': '表单提交',
        'email_click': '点击邮箱', 'chat_online': '在线聊天',
        'fill_contact': '自动目标：填写联系方式'}


def metrica(params):
    url = 'https://api-metrika.yandex.net/stat/v1/data?' + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOKEN})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


# ---- Direct 报表 ----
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

# ---- Metrica: Direct 每日会话+转化 ----
mvals = 'ym:s:visits,' + ','.join('ym:s:goal%sreaches' % g for g in KEY)
d = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
             'metrics': mvals, 'dimensions': 'ym:s:date',
             'filters': DIRECT, 'sort': 'ym:s:date', 'limit': 100})
mday = {}
for row in d.get('data', []):
    dt = row['dimensions'][0].get('name')
    v = row['metrics']
    conv = [int(float(x)) for x in v[1:]]
    mday[dt] = {'sess': int(float(v[0])), 'conv': conv, 'tot': sum(conv)}

# ---- Metrica: Direct 按系列会话 ----
d2 = metrica({'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
              'metrics': mvals, 'dimensions': 'ym:s:lastDirectClickOrderName',
              'filters': DIRECT, 'limit': 30})
mcamp = {}
for row in d2.get('data', []):
    nm = row['dimensions'][0].get('name', '')
    v = row['metrics']
    conv = [int(float(x)) for x in v[1:]]
    mcamp[nm] = {'sess': int(float(v[0])), 'conv': conv, 'tot': sum(conv)}

# ---- 各来源转化对比 ----
CASES = [(None, '全部来源'),
         ("ym:s:lastTrafficSource=='ad'", '广告流量合计(含Google)'),
         (DIRECT, '仅 Yandex Direct'),
         ("ym:s:lastTrafficSource=='organic'", '自然搜索'),
         ("ym:s:lastTrafficSource=='direct'", '直接访问')]
src_rows = []
for filt, label in CASES:
    p = {'ids': COUNTER, 'date1': '2026-11-16', 'date2': '2026-12-02',
         'metrics': ','.join('ym:s:goal%sreaches' % g for g in KEY), 'limit': 1}
    if filt:
        p['filters'] = filt
    try:
        dd = metrica(p)
        vals = [int(float(x)) for x in dd.get('totals', [0] * len(KEY))]
        src_rows.append((label, vals, sum(vals)))
    except Exception:
        src_rows.append((label, [0] * len(KEY), 0))

# ---- 生成 xlsx ----
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = Workbook()
HEAD = PatternFill('solid', fgColor='1F4E79')
HF = Font(bold=True, color='FFFFFF', size=11)
RED = PatternFill('solid', fgColor='FCE4E4')
YEL = PatternFill('solid', fgColor='FFF2CC')
GRN = PatternFill('solid', fgColor='E2EFDA')
T = Side(style='thin', color='BFBFBF')
BD = Border(left=T, right=T, top=T, bottom=T)


def head(ws, n, row=1):
    for c in range(1, n + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEAD
        cell.font = HF
        cell.alignment = Alignment('center', 'center', wrap_text=True)
        cell.border = BD


def w(ws, ws_widths):
    for i, x in enumerate(ws_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = x


# Sheet1 每日
ws = wb.active
ws.title = '每日趋势'
ws.append(['日期', '展现', '点击', 'CTR%', '花费$', '均价$',
           'Direct会话', '点击→会话%', '转化', '单转化成本$'])
head(ws, 10)
for dt in sorted(byday):
    v = byday[dt]
    m = mday.get(dt, {'sess': 0, 'tot': 0})
    ctr = v['clicks'] / v['impr'] * 100 if v['impr'] else 0
    cpc = v['cost'] / v['clicks'] if v['clicks'] else 0
    rate = m['sess'] / v['clicks'] * 100 if v['clicks'] else 0
    ws.append([dt, v['impr'], v['clicks'], round(ctr, 2), round(v['cost'], 2),
               round(cpc, 2) if cpc else '--', m['sess'],
               round(rate, 1) if v['clicks'] else '--', m['tot'],
               round(v['cost'] / m['tot'], 2) if m['tot'] else '--'])
w(ws, [12, 9, 9, 9, 11, 10, 12, 14, 9, 13])

# Sheet2 系列
ws2 = wb.create_sheet('系列表现')
ws2.append(['系列', '展现', '点击', '花费$', '预算占比%', 'CTR%', '均价$',
            'Direct会话', '每会话成本$', '转化', '单转化成本$'])
head(ws2, 11)
tc = sum(v['cost'] for v in bycamp.values())
for nm, v in sorted(bycamp.items(), key=lambda x: -x[1]['cost']):
    if v['impr'] == 0:
        continue
    m = mcamp.get(nm, {'sess': 0, 'tot': 0})
    ctr = v['clicks'] / v['impr'] * 100 if v['impr'] else 0
    cpc = v['cost'] / v['clicks'] if v['clicks'] else 0
    ws2.append([nm, v['impr'], v['clicks'], round(v['cost'], 2),
                round(v['cost'] / tc * 100, 1) if tc else 0,
                round(ctr, 2), round(cpc, 2) if cpc else '--',
                m['sess'], round(v['cost'] / m['sess'], 2) if m['sess'] else '--',
                m['tot'], round(v['cost'] / m['tot'], 2) if m['tot'] else '--'])
w(ws2, [32, 9, 9, 11, 12, 9, 10, 12, 14, 9, 13])

# Sheet3 转化归属
ws3 = wb.create_sheet('转化归属')
ws3.append(['流量来源'] + [DESC[n] for n in KEY.values()] + ['合计'])
head(ws3, 7)
for label, vals, tot in src_rows:
    ws3.append([label] + vals + [tot])
    if label == '仅 Yandex Direct':
        for c in range(1, 8):
            ws3.cell(row=ws3.max_row, column=c).fill = RED
w(ws3, [26, 15, 14, 13, 13, 22, 9])

# Sheet4 诊断
ws4 = wb.create_sheet('诊断结论')
ws4.append(['项目', '结论', '依据'])
head(ws4, 3)
diag = [
    ('Yandex Direct 转化', '0 次（11-16 ~ 12-02）',
     'Metrica 按 ym:s:lastDirectClickOrderName 筛选，67 个会话，5 个关键目标全为 0'),
    ('广告流量转化 65 次', '几乎全部来自 Google Ads',
     'ym:s:lastTrafficSource==ad 是各平台总和，非 Yandex 专属'),
    ('Direct 报表 Conversions=0', '与 Metrica 一致，不是漏报',
     '关键目标已于 12-02 10:00 标记，此前历史转化不会回溯'),
    ('样本量', '仅 67 个 Direct 会话（约 10 天）',
     '按 2% 转化率期望 1.3 次，出现 0 次属正常波动'),
    ('点击→会话率', '偏低，11-30 仅 17.9%',
     '可能存在 WAF 拦截或落地页加载慢，建议核查'),
    ('预算状态', '已跑满 $120/周',
     '11-30 $21.40、12-01 $17.55，均超日均 $17'),
]
for r in diag:
    ws4.append(list(r))
w(ws4, [24, 34, 62])

# Sheet5 下周观察
ws5 = wb.create_sheet('下周观察')
ws5.append(['观察项', '当前基线', '目标', '判断标准与动作'])
head(ws5, 4)
watch = [
    ('Direct 转化数', '0', '> 0',
     '关键目标已标记，新转化应被记录。仍为 0 则查 Direct 转化中心是否需勾选'),
    ('Direct 会话数', '67 / 10天 ≈ 6.7/天', '> 10/天',
     '偏低说明预算被点击单价吃掉了，或点击→会话率有问题'),
    ('点击→会话率', '53%（11-30 仅 17.9%）', '> 75%',
     '低于 50% 优先查 WAF/落地页速度，不是广告问题'),
    ('垃圾流量占比', '13%（12-01~02）', '< 5%',
     '第四轮清理已完成，看是否继续下降'),
    ('单次转化成本', '无数据', '< $30',
     '对比 Google 单询盘成本，决定是否加预算'),
    ('日均花费', '$17（已跑满）', '维持或加至 $28',
     '有转化后再加，不提前加'),
    ('新增询盘', '0（无客户反馈来源）', '日均 0.5+',
     '对比 Google 日均 10 个'),
]
for r in watch:
    ws5.append(list(r))
w(ws5, [20, 26, 18, 56])

# Sheet6 账户配置
ws6 = wb.create_sheet('账户配置')
ws6.append(['项目', '当前值', '说明'])
head(ws6, 3)
cfg = [
    ('系列结构', '4 产品 + 1 品牌', 'Lighting/EMC/Environmental/Electrical Safety + Brand'),
    ('周预算', '$120', 'L&P $25 / EMC $50 / Env $25 / Elec $10 / Brand $10'),
    ('竞价策略', 'WB_MAXIMUM_CLICKS', '优化点击，非转化'),
    ('产品范围', '20 个（不照搬官网 23 小类）', '按实际售卖 + 历史订单筛选'),
    ('地区', '10 个 CIS 国家', 'RU/BY/KZ/UZ/AZ/AM/GE/KG/MD/TJ'),
    ('关键词', '212 个（3 个暂停）', '从 88 扩充，已做 4 轮否词清理'),
    ('素材完整度', '20/20', '图片 + 快速链接 + 显示路径 + 标题 + 正文'),
    ('Metrica 计数器', '45633777', '已绑定 5 个系列'),
    ('关键目标', '5 个（12-02 标记）', 'tel_click / wpform / email / chat / 填联系方式'),
    ('Google Ads 对照', '$300–600/天，约 10 询盘/天', 'Yandex 为其约 1/65 预算'),
]
for r in cfg:
    ws6.append(list(r))
w(ws6, [18, 30, 52])

wb.save(r'D:\20261126-cis-ads\yandex-cis-weekly-tracker.xlsx')
print('saved')
