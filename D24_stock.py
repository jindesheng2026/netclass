# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer,pickable,txt_reason FROM questions WHERE txt_reason LIKE '%选项空壳%' ORDER BY id""").fetchall()
print("命中",len(rows))
print("题型",collections.Counter(r[2] for r in rows))
print("pickable",collections.Counter(r[9] for r in rows))
print("ha",collections.Counter(r[7] for r in rows))
def parse_opt(opt):
    if not opt: return []
    try:
        v=json.loads(opt)
        if isinstance(v,list): return [str(x) for x in v]
    except Exception: pass
    return [x.strip() for x in re.split(r'\n+',opt) if x.strip()]
len_c=collections.Counter(); empty=0
for r in rows:
    ol=parse_opt(r[4]); len_c[len(ol)]+=1
    if any(x.strip()=='' for x in ol): empty+=1
print("选项条数分布",dict(len_c)," 含空元素",empty)
for r in rows[:10]:
    print("="*70)
    print(f"#{r[0]} rid={r[1]} {r[2]} ans={r[5]!r}")
    print(" STEM:",(r[3] or '')[:90].replace('\n','|'))
    print(" OPTS:",repr(r[4])[:200])
db.close()
