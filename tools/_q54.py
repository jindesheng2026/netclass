import sqlite3, csv, sys, os
sys.path.insert(0, r'E:\jin\netclass\tools'); os.chdir(r'E:\jin\netclass\tools')
import fix_empty_subject as F
ids=set()
for p in (r'E:\jin\netclass\data\export\未标科目_出池卷清单_20261205.csv',
          r'E:\jin\netclass\data\export\未标科目_剩余待判_20261205.csv'):
    ids |= set(int(r['资源id']) for r in csv.DictReader(open(p, encoding='utf-8-sig')))
c=sqlite3.connect(F.DB, timeout=60); c.text_factory=str; cur=c.cursor()
revert=[]
for rid in ids:
    r=cur.execute("select id,name,path,coalesce(subject,'') from resources where id=?",(rid,)).fetchone()
    if not r or not r[3]: continue
    if not F.pick_by_path(r[1], r[2]):     # 当初靠内容打分判的：卷名/路径没有学科词
        revert.append((rid, r[3], (r[1] or '')[:40]))
print('回退（内容打分判的）', len(revert))
for x in revert[:20]: print('   ', x)
for rid, subj, nm in revert:
    cur.execute("update resources set subject='' where id=?", (rid,))
    cur.execute("update questions set cond_bad=1, cond_reason='未标科目', pickable=0 where resource_id=?", (rid,))
c.commit()
print('回退完成')
c.close()
