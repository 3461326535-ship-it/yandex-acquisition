from PIL import Image
import os

BASE = r'Z:\lisun_nkYyc'

PICK = {
    'LSG-6000': 'LSG-6000_1.jpg',
    'LPCE-2': 'LPCE-2_1.jpg',
    'LMS-6000': 'LMS-6000_1.jpg',
    'EMI-9KB': 'EMI-9KB_1.jpg',
    'SG61000-5': 'SG61000-5_1.jpg',
    'ESD61000-2': 'ESD61000-2_1.jpg',
    'EFT61000-4': 'EFT61000-4_1.jpg',
    'CSS61000-11': 'CSS61000-11_1.jpg',
    'EMS-ISO7637': 'EMS-ISO7637_1.jpg',
    'LS-ISO16750': 'LS-ISO16750.jpg',
    'RFCI61000-6': 'RFCI61000-6_1.jpg',
    'LSHF61000': 'LSHF61000-3-2_1.jpg',
    'LS-PA80M1G': 'LS-PA80M1G-300W_1.jpg',
    'AC-3M': 'AC-3M_1.jpg',
    'GTEM-2': 'GTEM-2_1.jpg',
    'JL-X': 'JL-X_1.jpg',
    'GDJS-015B': 'GDJS-015B_1.jpg',
    'UV-263LS': 'UV-263LS_1.jpg',
    'YWX': 'YWX_1.jpg',
    'ZRS-3H': 'ZRS-3H_1.jpg',
}

print('%-16s %-26s %-12s %-10s %s' % ('model', 'file', 'size', 'ratio', 'status'))
for model, fn in PICK.items():
    p = os.path.join(BASE, fn)
    if not os.path.exists(p):
        print('%-16s %-26s MISSING' % (model, fn))
        continue
    im = Image.open(p)
    w, h = im.size
    kb = os.path.getsize(p) // 1024
    ratio = w / h
    ok = 'OK' if (w >= 450 and h >= 450) else 'SMALL'
    if ratio > 1.6 or ratio < 0.6:
        ok += ' RATIO'
    print('%-16s %-26s %-12s %-10s %s %dKB' % (model, fn, '%dx%d' % (w, h), '%.2f' % ratio, ok, kb))
