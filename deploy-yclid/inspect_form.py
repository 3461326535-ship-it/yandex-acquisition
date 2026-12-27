import json

for line in open('/tmp/forms.hex', encoding='utf-8'):
    line = line.rstrip('\n')
    if not line:
        continue
    try:
        pid, hexed = line.split('\t', 1)
        data = json.loads(bytes.fromhex(hexed).decode('utf-8'))
    except Exception as exc:
        print('skip', line[:20], exc)
        continue
    fields = data.get('fields') or {}
    for fid, field in fields.items():
        label = str(field.get('label', '')).strip().lower()
        if label in ('yclid', 'gclid', 'gbraid', 'wbraid'):
            print('post=%s form_id=%s field_id=%s type=%s label=%s default=%r' % (
                pid, data.get('id'), fid, field.get('type'),
                field.get('label'), str(field.get('default_value'))[:40]))
