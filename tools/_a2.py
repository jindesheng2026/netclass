import csv,io,os,sqlite3,collections,fitz,sys
sys.stderr=open(os.devnull,'w')
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
rows=[r for r in csv.DictReader(io.open(p,encoding='utf-8-sig')) if r['级别']=='A']
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
info={r[0]:r for r in c.execute("select id,name,ext,path from resources")}
sym_fonts=('SymbolMT','Symbol','MT-Extra','MTExtra','Wingdings','Wingdings2','Wingdings3','MSymbol')
cnt=collections.Counter(); per=[]
step=max(1,len(rows)//40)
for r in rows[::step][:40]:
    rid=int(r['卷id']); rec=info.get(rid)
    if not rec: continue
    try:
        d=fitz.open(rec[3])
    except Exception: cnt['打不开']+=1; continue
    sym=oth=fffd=0; fonts=collections.Counter()
    for pno in range(min(5,d.page_count)):
        for b in d[pno].get_text('rawdict')['blocks']:
            for l in b.get('lines',[]):
                for s in l.get('spans',[]):
                    for ch in s['chars']:
                        o=ord(ch['c'])
                        if o==0xFFFD: fffd+=1
                        elif 0xE000<=o<=0xF8FF:
                            f=s['font'] or ''
                            if any(k in f for k in sym_fonts): sym+=1; fonts[f]+=1
                            else: oth+=1; fonts[f]+=1
    d.close()
    kind='Symbol类' if sym>fffd and sym>oth else ('FFFD为主' if fffd>=max(sym,oth) else ('其它PUA' if oth else '无PUA'))
    cnt[kind]+=1
    per.append((rid,r['卷名'][:34],sym,oth,fffd,kind,list(fonts.items())[:2]))
print('抽样',len(per),'分类',dict(cnt))
for x in per[:18]:
    print('  %s %-34s sym=%-4d oth=%-4d fffd=%-4d %s %s'%(x[0],x[1],x[2],x[3],x[4],x[5],x[6]))
