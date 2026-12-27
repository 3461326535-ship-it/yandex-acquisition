from pathlib import Path
import csv, json
from openpyxl import load_workbook

paths = [
 r'D:\Downloads\cis_quotations_detail.csv',
 r'D:\Downloads\cis_quotations_main.csv',
 r'D:\Downloads\cis_orders_detail.csv',
 r'D:\Downloads\cis_orders_main.csv',
 r'D:\Downloads\google setup-20260527.xlsx',
 r'D:\Downloads\LISUN_俄语站翻译问题.xlsx',
]
out=[]
for raw in paths:
    p=Path(raw)
    item={'path':str(p),'exists':p.exists(),'size':p.stat().st_size if p.exists() else None}
    if not p.exists():
        out.append(item); continue
    if p.suffix.lower()=='.csv':
        enc=None; rows=[]
        for candidate in ('utf-8-sig','utf-8','gb18030'):
            try:
                with p.open('r',encoding=candidate,newline='') as f:
                    reader=csv.reader(f)
                    for i,row in enumerate(reader):
                        rows.append(row)
                        if i>=5: break
                enc=candidate; break
            except UnicodeDecodeError:
                rows=[]
        with p.open('r',encoding=enc,newline='') as f:
            count=sum(1 for _ in f)-1
        item.update({'type':'csv','encoding':enc,'data_rows':count,'sample':rows})
    else:
        try:
            wb=load_workbook(p,read_only=True,data_only=False)
            sheets=[]
            for ws in wb.worksheets:
                sample=[]
                for row in ws.iter_rows(min_row=1,max_row=min(ws.max_row,8),values_only=True):
                    sample.append(list(row[:min(ws.max_column,20)]))
                sheets.append({'name':ws.title,'rows':ws.max_row,'cols':ws.max_column,'sample':sample})
            item.update({'type':'xlsx','sheets':sheets})
        except Exception as exc:
            item.update({'type':'xlsx','error':type(exc).__name__ + ': ' + str(exc)})
    out.append(item)
Path(r'D:\20261126-cis-ads\source_inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print('wrote source_inventory.json')
