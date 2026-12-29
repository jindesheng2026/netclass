import csv,re
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\指数修复_20261205.csv",encoding='utf-8-sig')))
bad=re.compile(r'log[²³]|lg[²³]|ln[²³]|sin[²³]|cos[²³]|tan[²³]|\([123]\)[²³]|（[123]）[²³]')
n=0
for r in rows:
    for f in ('新题干','新选项','新解析'):
        m=bad.search(r[f])
        if m:
            i=m.start(); print("#%s %s %r"%(r['题id'],f,r[f][max(0,i-25):i+15])); n+=1
            if n>8: break
    if n>8: break
print("可疑",n,"总",len(rows))
tgt=[r for r in rows if r['题id']=='1287846']
print("目标题:", tgt[0]['新选项'] if tgt else '未命中')
