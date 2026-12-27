from pathlib import Path
from urllib.parse import urlparse
import json, re
from openpyxl import load_workbook

ROOT=Path(r'D:\20261126-cis-ads')
ads=json.loads((ROOT/'current-ads-full.json').read_text(encoding='utf-8'))['result']['Ads']
groups=json.loads((ROOT/'current-adgroups-full.json').read_text(encoding='utf-8'))['result']['AdGroups']
kws=json.loads((ROOT/'current-keywords-full.json').read_text(encoding='utf-8'))['result']['Keywords']

def norm(u):
    p=urlparse((u or '').strip())
    return (p.netloc.lower()+p.path.rstrip('/')).replace('www.lisungroup.com','ru.lisungroup.com')

group_by_id={g['Id']:g for g in groups}
kw_by_group={}
for k in kws:
    if k.get('Keyword')=='---autotargeting': continue
    kw_by_group.setdefault(k['AdGroupId'],[]).append(k['Keyword'])
ads_by_url={}
for a in ads:
    href=(a.get('TextAd') or {}).get('Href')
    if href: ads_by_url.setdefault(norm(href),[]).append(a)

wb=load_workbook(r'D:\Downloads\LISUN_俄语站翻译问题.xlsx',read_only=True,data_only=True)
ws=wb['唯一URL']
rows=[]
for vals in ws.iter_rows(min_row=2,values_only=True):
    if vals[0] and int(vals[0])<=20:
        rows.append({'index':int(vals[0]),'url':vals[1],'direction':vals[4]})

cats={
 'Lighting_Photometry':set(range(1,4)),
 'EMC':set(list(range(4,11))+list(range(15,20))),
 'Environmental':set(range(11,15)),
 'Electrical_Safety':{20},
}
region_ids=[149,159,167,168,169,171,207,208,209,225]
# Prefer RU campaign copies, then any existing copy.
preference={716087815:0,716087816:0,716087817:0,716087818:1,716087819:2,716087820:2,716087821:2,716087822:3}

def short_title(s):
    s=(s or '').strip()
    if len(s)<=56:return s
    cut=s[:56]
    if ' ' in cut: cut=cut.rsplit(' ',1)[0]
    return cut.rstrip(' .,:;-')

campaigns=[]; unmatched=[]; source_map=[]
for cat, idxs in cats.items():
    camp_ref='CIS_'+cat
    camp={'ref':camp_ref,'name':'CIS_2026_'+cat,'regionIds':region_ids,'groups':[]}
    for row in rows:
        if row['index'] not in idxs: continue
        candidates=ads_by_url.get(norm(row['url']),[])
        if not candidates:
            unmatched.append(row); continue
        candidates=sorted(candidates,key=lambda a:preference.get(a['CampaignId'],9))
        ad=candidates[0]; gids=sorted({x['AdGroupId'] for x in candidates})
        # Union keywords and negatives across every existing duplicate for this landing page.
        terms=[]; neg=[]
        for gid in gids:
            terms.extend(kw_by_group.get(gid,[]))
            neg.extend(((group_by_id.get(gid,{}).get('NegativeKeywords') or {}).get('Items') or []))
        terms=list(dict.fromkeys(x.strip() for x in terms if x and x.strip()))
        neg=list(dict.fromkeys(x.strip() for x in neg if x and x.strip()))
        ta=ad['TextAd']; group_name=f"P{row['index']:02d}_{group_by_id[ad['AdGroupId']]['Name']}"
        g={
          'ref':f"{camp_ref}_P{row['index']:02d}", 'name':group_name,
          'regionIds':region_ids, 'negativeKeywords':neg,
          'ad':{'title':short_title(ta['Title']),'title2':'Поставка в страны СНГ','text':ta['Text'],'href':row['url']},
          'keywords':terms,
        }
        camp['groups'].append(g)
        source_map.append({'index':row['index'],'direction':row['direction'],'category':cat,'newGroup':group_name,
                           'sourceCampaign':ad['CampaignId'],'sourceGroup':ad['AdGroupId'],'duplicateGroups':gids,
                           'keywords':len(terms),'negatives':len(neg),'url':row['url']})
    campaigns.append(camp)
plan={'mode':'draft-only','startDate':'2026-11-27','campaigns':campaigns}
(ROOT/'cis-20-products-restructure-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'cis-20-products-source-map.json').write_text(json.dumps({'unmatched':unmatched,'mapping':source_map},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'campaigns':len(campaigns),'groups':sum(len(c['groups']) for c in campaigns),'keywords':sum(len(g['keywords']) for c in campaigns for g in c['groups']),'unmatched':unmatched},ensure_ascii=False))
