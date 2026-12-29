# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
SAFE=[2264678,2264683,2264687,2264697,2264712,2264720,2264725,2264726,2264733,2264745,2264759,2264783,2264784,2264785,2264802,2264803,2264805,2264806,2264811,2264839,2264840,2264846,2264848,2264868,2264871,2268616,2268706,2268763,2268841,2268900,2268956,2269003,2269052,2269067,2269080,2269107,2269156,2269209,2269250,2269391,2270192,2270292,2272022]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
miss=[]
for q in SAFE:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    stem=r['stem']; ana=(r['analysis'] or '').strip(); ans=(r['answer'] or '').strip()
    i=stem.find('【答案】'); tail=stem[i+len('【答案】'):].strip(' ．.。；;')
    in_ana=tail in ana if tail else True
    flag='OK' if (ans or in_ana) else 'MISS-值不在ana'
    if not ans and not in_ana: miss.append(q)
    print(f"#{q} ans={repr(ans)} tail={repr(tail)} in_ana={in_ana} [{flag}]")
print('=== 丢答案风险',len(miss),miss)
db.close()
