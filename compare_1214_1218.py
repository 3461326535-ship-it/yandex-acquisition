"""对比 12-07~12-11 与 12-14~12-18（各 5 天）的系列表现。"""
PRE = {
    'CIS_Search_Brand': (98, 10, 2.25, 0),
    'CIS_2026_Lighting_Photometry': (304, 25, 18.18, 1),
    'CIS_2026_EMC': (1579, 67, 42.56, 0),
    'CIS_2026_Environmental': (565, 28, 23.71, 1),
    'CIS_2026_Electrical_Safety': (1763, 74, 3.15, 0),
    'CIS_2026_Products_20_SevenCountries': (1592, 46, 18.47, 0),
}
CUR = {
    'CIS_Search_Brand': (104, 6, 1.27, 0),
    'CIS_2026_Lighting_Photometry': (426, 19, 12.98, 0),
    'CIS_2026_EMC': (1002, 53, 26.08, 0),
    'CIS_2026_Environmental': (714, 24, 23.90, 0),
    'CIS_2026_Electrical_Safety': (12237, 626, 6.81, 3),
    'CIS_2026_Products_20_SevenCountries': (1646, 40, 20.60, 0),
}

print('%-40s %8s %8s %7s %7s %7s %7s' % ('series', 'imp', 'clk', 'CTR%', 'cost', 'CPC', 'conv'))
for name in PRE:
    a = PRE[name]
    b = CUR[name]
    print('%-40s %8d %8d %6.2f%% %7.2f %7.2f %7d' % (name, a[0], a[1], a[1] / a[0] * 100, a[2], a[2] / a[1], a[3]))
    print('%-40s %8d %8d %6.2f%% %7.2f %7.2f %7d  | imp %+5.0f%% clk %+5.0f%% cost %+5.0f%% cpc %+5.0f%%' % (
        '  -> 12-14~18', b[0], b[1], b[1] / b[0] * 100, b[2], b[2] / b[1], b[3],
        (b[0] / a[0] - 1) * 100, (b[1] / a[1] - 1) * 100, (b[2] / a[2] - 1) * 100,
        (b[2] / b[1] / (a[2] / a[1]) - 1) * 100))


def total(d, skip=None):
    vals = [v for k, v in d.items() if k != skip]
    return (sum(v[0] for v in vals), sum(v[1] for v in vals), sum(v[2] for v in vals), sum(v[3] for v in vals))


for label, skip in [('ALL', None), ('SEARCH ONLY (no Electrical)', 'CIS_2026_Electrical_Safety')]:
    a = total(PRE, skip)
    b = total(CUR, skip)
    print('\n', label)
    print('  prev: imp %d clicks %d CTR %.2f%% cost $%.2f CPC $%.2f conv %d' % (a[0], a[1], a[1] / a[0] * 100, a[2], a[2] / a[1], a[3]))
    print('  cur : imp %d clicks %d CTR %.2f%% cost $%.2f CPC $%.2f conv %d' % (b[0], b[1], b[1] / b[0] * 100, b[2], b[2] / b[1], b[3]))
    print('  delta: imp %+.1f%% clicks %+.1f%% cost %+.1f%% CPC %+.1f%%' % (
        (b[0] / a[0] - 1) * 100, (b[1] / a[1] - 1) * 100, (b[2] / a[2] - 1) * 100,
        (b[2] / b[1] / (a[2] / a[1]) - 1) * 100))
