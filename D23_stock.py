# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer,pickable,txt_reason FROM questions WHERE txt_reason LIKE '%B06%' ORDER BY id""").fetchall()
print("命中",len(rows),"题型",collections.Counter(r[2] for r in rows),"pickable",collections.Counter(r[8] for r in rows))
bad=re.compile(r'[æçèø骣Åðïîíì£³𝓪𝒂𝒃𝒄𝒹𝒆𝒻𝑎𝑏𝑐𝑑𝑒𝑓]')
loc=collections.Counter(); char=collections.Counter(); n=0
for r in rows:
    for fld,idx in (('stem',3),('options',4),('answer',5),('analysis',6)):
        t=r[idx] or ''
        if bad.search(t): loc[fld]+=1
        for ch in bad.findall(t): char[ch]+=1
print("坏码位置",dict(loc))
print("坏码字符",dict(char.most_common()))
for r in rows[:12]:
    n+=1
    print("="*70)
    print(f"#{r[0]} rid={r[1]} {r[2]} ans={r[5]!r}")
    print(" STEM:",(r[3] or '')[:120].replace('\n','|'))
db.close()
