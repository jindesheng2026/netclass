# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
bk=sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d26m02_*')))[-1]
js=glob.glob(os.path.join(bk,'*.json'))
print('备份目录',os.path.basename(bk),'JSON',len(js))
print('归档宽表本行数',db.execute("SELECT COUNT(*) FROM _pool_del_bak_full WHERE src LIKE 'DEL_%' OR src='EDGE_WMF'").fetchone()[0])
print('留痕行数',db.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D26-M02-DEL'").fetchone()[0])
# 待删题是否已不在库
ids=[int(r['qid']) for r in csv.DictReader(open(r'E:\jin\netclass\scratch\D26\D26X_处置清单.csv',encoding='utf-8-sig')) if r['action']!='KEEP']
ph='%s'%','.join('?'*len(ids))
left=db.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph})",ids).fetchone()[0]
print('应删106 库内残留',left)
keep=[int(r['qid']) for r in csv.DictReader(open(r'E:\jin\netclass\scratch\D26\D26X_处置清单.csv',encoding='utf-8-sig')) if r['action']=='KEEP']
ph2='%s'%','.join('?'*len(keep))
print('KEEP5 仍在',db.execute(f"SELECT COUNT(*) FROM questions WHERE id IN ({ph2})",keep).fetchone()[0])
print('归档分档',dict(db.execute("SELECT src,COUNT(*) FROM _pool_del_bak_full WHERE src LIKE 'DEL_%' OR src='EDGE_WMF' GROUP BY src").fetchall()))
db.close()
