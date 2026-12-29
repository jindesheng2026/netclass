import csv,io,os,sqlite3,collections,re
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
rows=list(csv.DictReader(io.open(p,encoding='utf-8-sig')))
A=[r for r in rows if r['级别']=='A']
print('A 级',len(A),'题数合计',sum(int(r['题数'] or 0) for r in A))
print('学科',collections.Counter(r['学科'] for r in A).most_common())
print('年级',collections.Counter(r['年级'] for r in A).most_common())
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
ids=[int(r['卷id']) for r in A]
q='select id,name,ext,path from resources where id in (%s)'%','.join('?'*len(ids))
info={r[0]:r for r in cur.execute(q,ids)}
print('库内找到',len(info),'缺',len(ids)-len(info))
print('扩展名',collections.Counter(v[2] for v in info.values()).most_common())
miss=[i for i in ids if i not in info]; print('缺失 id 样例',miss[:5])
# 同目录同主干其它扩展
def stem(n):
    n=os.path.splitext(n)[0]
    n=re.sub(r'[（(](解析版|学生版|教师版|原卷版|答案版|含答案|原卷|解析)[）)]','',n)
    n=re.sub(r'_\d+$','',n)
    return n.strip()
by_dir=collections.defaultdict(list)
for rid,name,ext,path in cur.execute("select id,name,ext,path from resources"):
    by_dir[os.path.dirname(path or '')].append((rid,name,ext,os.path.basename(path or '')))
cand=collections.Counter(); detail=[]
for rid in ids:
    if rid not in info: continue
    _,name,ext,path=info[rid]
    d=os.path.dirname(path or ''); s=stem(name)
    other=[x for x in by_dir.get(d,[]) if x[0]!=rid and stem(x[1])==s and x[2]!=ext]
    if other:
        cand['有同目录兄弟']+=1
    else:
        cand['无']+=1
    detail.append((rid,name,ext,[(x[0],x[3]) for x in other[:2]]))
print('同目录同主干不同扩展：',dict(cand))
for x in detail[:8]: print(' ',x[0],x[1][:40],x[2],'候选',x[3])
