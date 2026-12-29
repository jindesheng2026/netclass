# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
rows=list(csv.reader(open(os.path.join(ROOT,'scratch','D32','单符号_候选.csv'),encoding='utf-8')))
rows=[r for r in rows[1:] if r]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
for r in rows:
    qid=int(r[0]); q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print('#%d NF'%qid); continue
    prot='EX' if qid in EX else ('gold' if qid in gold else ('ans' if qid in answ else ('mb' if qid in mb else '-')))
    stem=q['stem'] or ''
    # 留空形态：下划线/双空格空位
    blank='下划线' if '___' in stem else ('双空格' if re.search(r'[＞＜＝=]\s{2}|^\s{2}|\s{2}[，．。]',stem) else '填符')
    print('#%d rid%s %s ans=[%s] 空位=%s'%(qid,q['resource_id'],prot,q['answer'],blank))
    print('   ',repr(stem[:95]))
db.close()
