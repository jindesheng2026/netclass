import csv,random
rows=list(csv.DictReader(open(r"E:\jin\netclass\data\export\指数修复_20261205.csv",encoding='utf-8-sig')))
print(len(rows))
random.seed(11)
def diff(a,b):
    for i in range(min(len(a),len(b))):
        if a[i]!=b[i]:
            return a[max(0,i-18):i+16], b[max(0,i-18):i+16]
    return None,None
n=0
for r in random.sample(rows,14):
    for f,g in (('原题干','新题干'),('原选项','新选项'),('原解析','新解析')):
        o,nw=diff(r[f],r[g])
        if o:
            print("#%s %s"%(r['题id'],f))
            print("   - %r"%o); print("   + %r"%nw); n+=1
            break
print("样例",n)
