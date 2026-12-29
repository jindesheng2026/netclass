import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    rows=c.execute('select b.qid,b.stem o,q.stem n from _ansmix_bak b join questions q on q.id=b.qid').fetchall()
short=[(r[0],len(r[2] or ''),(r[2] or '').replace('\n',' / ')[:50]) for r in rows if len((r[2] or '').strip())<20]
print('截断题',len(rows),'其中截断后<20字',len(short))
for s in short[:10]: print(s)
lens=sorted(len((r[2] or '').strip()) for r in rows)
print('新题干长度分位 10%%/50%%/90%%',lens[len(lens)//10],lens[len(lens)//2],lens[len(lens)*9//10])
