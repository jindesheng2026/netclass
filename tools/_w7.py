import csv, json, re
rd=list(csv.reader(open(r'E:\jin\netclass\data\export\题型误判修复_明细_20261205.csv',encoding='utf-8-sig')))[1:]
bad=[]
for r in rd:
    if not r: continue
    opts=json.loads(r[3])
    for i,o in enumerate(opts):
        if re.search(r'[ABCD]\s*[．.、]',o) or re.search(r'（\d+\s*分）',o):
            bad.append((r[0],r[1],i,o[:60])); break
print('真错位',len(bad))
for b in bad[:12]: print(' ',b[0],'第%d项'%(b[2]+1),b[3])
