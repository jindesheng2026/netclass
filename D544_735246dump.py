# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute('SELECT * FROM questions WHERE resource_id=735246 ORDER BY seq,id').fetchall()
out=[]
for x in rows:
    imgs=json.loads(x['images'] or '[]')
    out.append(f"===== #{x['id']} seq{x['seq']} [{x['qtype']}] pick={x['pickable']} ha={x['has_answer']} 图{len(imgs)}")
    out.append('STEM: '+(x['stem'] or ''))
    out.append('OPT:  '+(x['options'] or ''))
    out.append('ANS:  '+(x['answer'] or ''))
    out.append('ANA:  '+(x['analysis'] or '')[:400])
    out.append('IMG:  '+','.join(imgs))
open(r'E:\jin\netclass\scratch\D544\735246_pool.txt','w',encoding='utf-8').write('\n'.join(out))
print('rows',len(rows),'written')
db.close()
