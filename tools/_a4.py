import csv,io,os,sqlite3,re,collections
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
rows=[r for r in csv.DictReader(io.open(p,encoding='utf-8-sig')) if r['级别']=='A']
def f(x):
    try: return float(x)
    except: return 0.0
need=[r for r in rows if f(r['FFFD%'])>=0.5]
print('需换源（FFFD 为主）',len(need),'卷',sum(int(r['题数'] or 0) for r in need),'题')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
info={r[0]:(r[1],r[2],r[3]) for r in c.execute("select id,path,name,ext from resources")}
def stem(n):
    n=os.path.splitext(n)[0]
    n=re.sub(r'[（(]\s*(解析版|学生版|教师版|原卷版|答案版|含答案|含解析|原卷|解析|试题|试卷)\s*[）)]','',n)
    n=re.sub(r'_\d+$','',n)
    return re.sub(r'\s+','',n).strip()
dirs=collections.defaultdict(list)
for r in need:
    rid=int(r['卷id']); rec=info.get(rid)
    if rec: dirs[os.path.dirname(rec[1])].append((rid,rec))
print('分布在',len(dirs),'个目录')
found=[]; nofound=[]
for d,items in dirs.items():
    try: files=os.listdir(d)
    except Exception as e: files=[]
    fmap={}
    for fn in files:
        fmap.setdefault(stem(fn),[]).append(fn)
    for rid,rec in items:
        s=stem(rec[2]); base=os.path.splitext(rec[2])[0]
        cands=[fn for fn in fmap.get(s,[]) if os.path.splitext(fn)[1].lower() in ('.docx','.doc')]
        if not cands:
            cands=[fn for fn in files if os.path.splitext(fn)[1].lower() in ('.docx','.doc') and base[:14] and base[:14] in fn]
        if cands: found.append((rid,rec[2],cands[0]))
        else: nofound.append((rid,rec[2]))
print('找到 docx/doc 源：%d 卷；找不到：%d 卷'%(len(found),len(nofound)))
for x in found[:10]: print('  ✓',x[0],x[1][:40],'→',x[2][:44])
print('--- 找不到样例')
for x in nofound[:8]: print('  ✗',x[0],x[1][:50])
p2=r'E:\jin\netclass\data\export\A级换源_候选_20261205.csv'
with io.open(p2,'w',encoding='utf-8-sig',newline='') as fo:
    w=csv.writer(fo); w.writerow(['卷id','原PDF','候选docx','状态'])
    for x in found: w.writerow([x[0],x[1],x[2],'有候选'])
    for x in nofound: w.writerow([x[0],x[1],'','无'])
print('清单',p2)
