import json
from collections import defaultdict
from pathlib import Path

cur = json.loads(Path(r'D:\20261126-cis-ads\kw-current-all.json').read_text(encoding='utf-8'))
old = json.loads(Path(r'D:\20261126-cis-ads\kw-old29685287.json').read_text(encoding='utf-8'))
new_groups = json.loads(Path(r'D:\20261126-cis-ads\current-adgroups-full.json').read_text(encoding='utf-8'))['result']['AdGroups']
gname = {g['Id']: g['Name'] for g in new_groups}

def summarize(data, label):
    per = defaultdict(list)
    for k in data['result']['Keywords']:
        if k.get('Keyword') == '---autotargeting':
            continue
        per[k['AdGroupId']].append(k['Keyword'])
    print('==', label, 'groups:', len(per), 'keywords:', sum(len(v) for v in per.values()))
    for gid, terms in sorted(per.items(), key=lambda kv: -len(kv[1]))[:12]:
        print(' ', gname.get(gid, gid), len(terms))
    return per

cur_per = summarize(cur, 'CURRENT CIS_2026')
old_per = summarize(old, 'OLD 29685287')
allold = []
for v in old_per.values():
    allold.extend(v)
print('\nOLD top keywords sample:', allold[:30])
print('\nCURRENT all terms count', sum(len(v) for v in cur_per.values()))
