import sys,os,csv,re,collections
sys.stderr=open('nul','w')
import fitz,sqlite3
from symbol_map import SYMBOL,MT_EXTRA
SYMFONT=re.compile(r'symbol|mt-?extra|euclid|tiger',re.I)
def table_for(f):
    l=f.lower()
    return MT_EXTRA if ('mt-extra' in l or 'mtextra' in l or 'mt extra' in l or 'euclid' in l or 'tiger' in l) else SYMBOL
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
vols=[r for r in csv.reader(open(r'E:\jin\netclass\data\export\A级纯PUA卷_20261205.csv',encoding='utf-8-sig'))][1:]
shown=0; applied=0
for rid,name,*_ in vols:
    rid=int(rid)
    p=cur.execute("select path from resources where id=?",(rid,)).fetchone()
    if not p or not p[0] or not os.path.exists(p[0]): continue
    try: d=fitz.open(p[0])
    except: continue
    seen=collections.defaultdict(collections.Counter)
    for i in range(d.page_count):
        try: dd=d[i].get_text('dict')
        except: continue
        for b in dd.get('blocks',[]):
            for l in b.get('lines',[]):
                for sp in l.get('spans',[]):
                    fn=sp.get('font','')
                    if not SYMFONT.search(fn): continue
                    tab=table_for(fn)
                    for ch in sp.get('text',''):
                        cp=ord(ch)
                        if 0xF020<=cp<=0xF0FF:
                            r=tab.get(cp-0xF000)
                            if r: seen[cp][r]+=1
    d.close()
    mp={cp:cc.most_common(1)[0][0] for cp,cc in seen.items()}
    if not mp: continue
    for qid,s,o,a,an in cur.execute("select id,stem,options,answer,analysis from questions where resource_id=?",(rid,)).fetchall():
        chg=False; out=[]
        for fld in (s,o,a,an):
            t=fld or ''; buf=[]
            for ch in t:
                cp=ord(ch)
                if 0xF020<=cp<=0xF0FF and cp in mp: buf.append(mp[cp]); chg=True
                else: buf.append(ch)
            out.append(''.join(buf))
        if chg:
            if shown<6:
                print('#%s 卷%s'%(qid,rid))
                print('  前:',re.sub(r'\s+',' ',s or '')[:110])
                print('  后:',re.sub(r'\s+',' ',out[0])[:110])
                shown+=1
            cur.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",(out[0],out[1],out[2],out[3],qid))
            applied+=1
c.commit()
print('已写库 %d 题'%applied)
