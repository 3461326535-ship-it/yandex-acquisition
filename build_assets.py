import json
import sys

sys.path.insert(0, r'D:\20261126-cis-ads\yandex-acquisition\scripts')
import cli


def call(service, payload, label):
    status, headers, text = cli.post(service, payload)
    print('== %s == HTTP %s' % (label, status))
    try:
        d = json.loads(text)
    except Exception:
        print(text[:600])
        return None
    if d.get('error'):
        print('ERR', d['error'].get('error_code'), d['error'].get('error_string'), d['error'].get('error_detail'))
        return None
    print(json.dumps(d, ensure_ascii=False)[:800])
    return d


def mk_sitelinks(adgroup_id, links):
    """在指定广告组下创建快速链接近集。"""
    payload = {"method": "add", "params": {"SitelinksSets": [{
        "Sitelinks": [{"Title": t, "Href": h} for t, h in links]
    }]}}
    return call('sitelinks', payload, 'add sitelinks')


def mk_vcard(phone, company):
    payload = {"method": "add", "params": {"VCards": [{
        "Phone": {"CountryCode": "+7", "CityCode": "", "PhoneNumber": phone},
        "CompanyName": company,
    }]}}
    return call('vcards', payload, 'add vcard')


if __name__ == '__main__':
    mk_sitelinks(5832353371, [
        ('Каталог камер IP', 'https://ru.lisungroup.com/products/ip-waterproof-dustproof/'),
        ('Испытания на влагу', 'https://ru.lisungroup.com/products/ip-waterproof-dustproof/waterproof-test.html'),
        ('Другие камеры', 'https://ru.lisungroup.com/products/environmental-test-chamber/'),
        ('Связаться с нами', 'https://ru.lisungroup.com/contact-us.html'),
    ])
