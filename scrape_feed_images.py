"""从俄语落地页抓取真实产品主图 URL。"""
import json
import re
import urllib.request

rows = json.load(open(r'D:\20261126-cis-ads\feed-rows.json', encoding='utf-8'))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'

results = []
for r in rows:
    url = r['url']
    imgs = []
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=25) as resp:
            html = resp.read().decode('utf-8', 'replace')
        # 找主图区 div.img_info 里的 data-src / src
        m = re.search(r'class="[^"]*img_info[^"]*"(.{0,8000}?)(?:class="[^"]*img_nav|</div>\s*</div>)',
                      html, re.S)
        block = m.group(1) if m else html
        cands = re.findall(r'data-src="([^"]+\.(?:jpg|jpeg|png|webp))"', block)
        cands += re.findall(r'src="([^"]+\.(?:jpg|jpeg|png|webp))"', block)
        for c in cands:
            if any(x in c.lower() for x in ('logo', 'icon', 'avatar', '/banner', 'placeholder')):
                continue
            if c.startswith('//'):
                c = 'https:' + c
            elif c.startswith('/'):
                c = 'https://ru.lisungroup.com' + c
            if c not in imgs:
                imgs.append(c)
        results.append({'key': r['key'], 'url': url, 'images': imgs[:5]})
        print('%-20s %d images' % (r['key'], len(imgs[:5])))
    except Exception as e:
        results.append({'key': r['key'], 'url': url, 'images': [], 'error': str(e)[:80]})
        print('%-20s ERR %s' % (r['key'], str(e)[:50]))

json.dump(results, open(r'D:\20261126-cis-ads\feed-images.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
ok = sum(1 for x in results if x['images'])
print('with images:', ok, '/', len(results))
