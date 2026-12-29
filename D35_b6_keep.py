# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
re_head=re.compile(r'[ \t]*[一二三四五六七八九十百]+、[^\n（）()]{2,22}（共\s*\d+\s*小题[^）]*）')
re_ttype=re.compile(r'[ \t]*（题型[一二三四五六七八九十]+）')
re_mod=re.compile(r'[ \t]*(页\s*基础过关练|题型[一二三四五六七八九十][:：、．. ]?[^\n]*)')
re_ex=re.compile(r'\d+\s*[．.、]')
def strip_title(s):
    orig=s; removed=[]; changed=True
    while changed:
        changed=False
        for rx in (re_head, re_ttype, re_mod):
            m=rx.search(s)
            if m and m.end()>=len(s)-2:
                st=m.start()
                if st>0 and s[st-1]=='\n': st-=1
                removed.append(s[st:m.end()]); s=s[:st].rstrip(); changed=True; break
    if s.strip()==orig.strip(): return orig,None
    return s,' | '.join(removed)
def safe(s):
    if len(s.strip())<5: return False,'太短'
    if s.count('【')!=s.count('】'): return False,'括号不配对'
    if s.count('【IMG:')>s.count('】'): return False,'IMG残缺'
    if s.rstrip().endswith('【') or s.rstrip().endswith('（'): return False,'尾括号残缺'
    return True,''
keep=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options,images FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    if not (re_head.search(s) or re_ttype.search(s) or re_mod.search(s)): continue
    m=re_head.search(s) or re_ttype.search(s) or re_mod.search(s)
    if m.end()<len(s)-6: continue
    ns,rem=strip_title(s)
    if not rem: continue
    ok,reason=safe(ns)
    if ok and re_ex.search(rem): ok,reason=False,'例题粘连'
    if ok: keep.append((q,rem,ns))
os.makedirs(r'E:\jin\netclass\scratch\D35',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D35\banner_strip_keep.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qt','ans','removed','old_tail','new_tail'])
    for q,rem,ns in keep:
        w.writerow([q['id'],q['resource_id'],q['qtype'],q['answer'],rem.replace('\n','/'),(q['stem'] or '')[-45:],ns[-45:]])
print('keep',len(keep))
# 抽样 30 题比对
import random
random.seed(7)
for q,rem,ns in random.sample(keep,min(30,len(keep))):
    print('#%d rid%s [%s] 剥:%s'%(q['id'],q['resource_id'],q['qtype'],rem.replace(chr(10),'/')[:50]))
    print('   OLD:',repr((q['stem'] or '')[-60:]))
    print('   NEW:',repr(ns[-60:]))
db.close()
