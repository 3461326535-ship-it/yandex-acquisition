from openpyxl import load_workbook
import json
p=r'D:\20261126-cis-ads\google-setup-repaired.xlsx'
wb=load_workbook(p,read_only=True,data_only=False)
out=[]
for ws in wb.worksheets:
    rows=[]
    for row in ws.iter_rows(min_row=1,max_row=min(ws.max_row,30),values_only=True):
        rows.append(list(row[:min(ws.max_column,30)]))
    out.append({'name':ws.title,'rows':ws.max_row,'cols':ws.max_column,'sample':rows})
open(r'D:\20261126-cis-ads\google_setup_inventory.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2,default=str))
print(wb.sheetnames)
