"""带延时重试地抓取全部 20 个落地页主图。"""
import json
import re
import time
import urllib.request

rows = json.load(open(r'D:\20261126-cis-ads\feed-rows.json', encoding='utf-8'))
prev = {x['key']: x for x in json.load(open(r'D:\20261126-cis-ads\feed-images.json', encoding='utf-8'))}
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')


def fetch(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': UA,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'ru-RU,ru;q=0.9,en;q=0.8',
                'Referer': 'https://ru.lisungroup.com/',
            })
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode('utf-8', 'replace')
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))
    return ''


results = []
for r in rows:
    key = r['key']
    old = prev.get(key, {})
    if old.get('images'):
        results.append(old)
        print('%-20s cached %d' % (key, len(old['images'])))
        continue
    try:
        html = fetch(r['url'])
        m = re.search(r'class="[^"]*img_info[^"]*"(.{0,9000}?)(?:class="[^"]*img_nav|</div>\s*</div>\s*</div>)',
                      html, re.S)
        block = m.group(1) if m else html
        cands = re.findall(r'data-src="([^"]+\.(?:jpg|jpeg|png|webp))"', block)
        cands += re.findall(r'src="([^"]+\.(?:jpg|jpeg|png|webp))"', block)
        imgs = []
        for c in cands:
            if any(x in c.lower() for x in ('logo', 'icon', 'avatar', '/banner', 'placeholder', 'flag')):
                continue
            if c.startswith('//'):
                c = 'https:' + c
            elif c.startswith('/'):
                c = 'https://ru.lisungroup.com' + c
            if c not in imgs:
                imgs.append(c)
        results.append({'key': key, 'url': r['url'], 'images': imgs[:5]})
        print('%-20s %d images' % (key, len(imgs[:5])))
    except Exception as e:
        results.append({'key': key, 'url': r['url'], 'images': [], 'error': str(e)[:80]})
        print('%-20s ERR %s' % (key, str(e)[:50]))
    time.sleep(2)

json.dump(results, open(r'D:\20261126-cis-ads\feed-images.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
ok = sum(1 for x in results if x['images'])
print('\nwith images: %d / %d' % (ok, len(results)))
