import re
def load(p):
    d={}
    for ln in open(p,encoding='utf-8',errors='ignore'):
        m=re.match(r'^(\d+) (\S+) 行数=(\d+) 算式题=(\d+)',ln)
        if m: d[int(m.group(1))]=int(m.group(4))
    return d
a=load(r'E:\jin\netclass\data\export\_slicer.log'); b=load(r'E:\jin\netclass\data\export\_redo.log')
diff=[(k,a[k],b.get(k,0)) for k in a if a[k]!=b.get(k,0)]
print('首轮卷',len(a),'重切卷',len(b),'差异卷',len(diff))
for x in sorted(diff,key=lambda t:t[1]-t[2],reverse=True)[:8]: print(x)
print('总量',sum(a.values()),sum(b.values()))
