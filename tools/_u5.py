import sqlite3, csv, json, re
lvl_rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv',encoding='utf-8-sig')))
A=[int(r['卷id']) for r in lvl_rows if r['级别']=='A']
allsets={int(r['卷id']):r for r in lvl_rows}
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
# 1) A 级整卷出池
nA=0
for i in range(0,len(A),300):
    part=A[i:i+300]
    nA+=cur.execute("update questions set cond_bad=1, cond_reason='公式层失效(卷级A)：根号/字母/选项塌陷', pickable=0 where resource_id in (%s)"%','.join('?'*len(part)),part).rowcount
c.commit()
with open(r'E:\jin\netclass\data\export\整卷出池_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    for rid in A:
        r=allsets[rid]
        w.writerow([rid,r['卷名'],r['题数'],'公式层失效A级：题干断裂%s/选项塌陷%s/乱插°%s，PUA %s%% FFFD %s%%'%(r['题干断裂'],r['选项塌陷'],r['题干乱插°'],r['PUA%'],r['FFFD%'])])
print('A 级整卷出池', len(A), '卷', nA, '题')
# 2) B/C 级题级命中出池（A 已整卷处理，跳过）
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\公式失效_题级出池_20261205.csv',encoding='utf-8-sig')))
bc=[int(r['题id']) for r in rows if r['卷级别'] in ('B','C')]
nB=0
for i in range(0,len(bc),500):
    part=bc[i:i+500]
    nB+=cur.execute("update questions set cond_bad=1, cond_reason='公式层失效(题级)：题干/选项残损', pickable=0 where id in (%s)"%','.join('?'*len(part)),part).rowcount
c.commit()
print('B/C 题级出池', nB)
print('合计出池', nA+nB)
