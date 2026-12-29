# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
rows=con.execute("""SELECT qid,rid,answer AS old,has_answer,stem FROM _pool_del_bak_full
  WHERE src='D39-FIX-MISMATCH' ORDER BY qid""").fetchall()
print('备份快照',len(rows))
cur={r[0]:r for r in con.execute("SELECT id,answer FROM questions WHERE id IN (%s)"%','.join('?'*len(rows)),[r[0] for r in rows])}
for qid,rid,old,ha,stem in rows:
    new=cur[qid][1]
    flag='（原对）' if old==new else ('（空补）' if old=='' else '（误标→%s）'%new)
    print(f'{qid}\trid{rid}\t{old or "∅"}\t→{new}\t{flag}\t{(stem or "")[:26]}')
con.close()
