# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
rows=con.execute('SELECT * FROM questions WHERE resource_id=16150 ORDER BY seq').fetchall()
print('rid16150 题数',len(rows))
for r in rows:
    imgs=[]
    try: imgs=json.loads(r['images']) if r['images'] else []
    except: pass
    print('='*70)
    print(f"#{r['id']} seq{r['seq']} {r['qtype']} ha={r['has_answer']} pick={r['pickable']} imgs={len(imgs)}")
    print(' STEM:',repr(r['stem'])[:150])
    print(' OPT :',repr(r['options'])[:120])
    print(' ANS :',repr(r['answer'])[:60])
    print(' ANA :',repr(r['analysis'])[:80])
# 源卷路径
print('='*70)
for t in ('resources','papers','sources'):
    try:
        cols=[x[1] for x in con.execute(f'PRAGMA table_info({t})')]
        print(t,'列',cols)
        row=con.execute(f'SELECT * FROM {t} WHERE id=16150').fetchone()
        if row: print('  ',dict(row))
    except Exception as e: print(t,'缺',e)
con.close()
