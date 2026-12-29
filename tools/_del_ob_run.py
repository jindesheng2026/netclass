# -*- coding: utf-8 -*-
"""删除全部 opts_bad=1 题 + 收尾（清单/计数/空卷/指纹）"""
import sys, sqlite3, os, csv, json, shutil, collections
sys.path.insert(0, r"E:\jin\netclass")
import mark_opts_bad as M
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB, timeout=300); con.row_factory = sqlite3.Row
rows = con.execute("""select q.id, q.resource_id, q.qtype, q.stem, q.options, q.answer, q.has_answer, r.subject s, r.name nm
  from questions q join resources r on r.id=q.resource_id where coalesce(q.opts_bad,0)=1""").fetchall()
print("待删", len(rows))
# 1) 清单
p = r"E:\jin\netclass\data\export\删除_选项坏题_20261206.csv"
c = collections.Counter()
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['题号','卷id','卷名','学科','题型','原因','题干前80','选项前120','答案'])
    for r in rows:
        rs = M.check(dict(r)) or ['历史标记']
        for x in rs: c[x] += 1
        w.writerow([r['id'], r['resource_id'], r['nm'], r['s'], r['qtype'], '+'.join(rs),
                    (r['stem'] or '').replace('\n',' ')[:80], (r['options'] or '')[:120], (r['answer'] or '')[:40]])
print("清单 ->", p, os.path.getsize(p)//1024, "KB")
print("原因分布：", dict(c.most_common()))
# 2) 删题
ids = [(r['id'],) for r in rows]
with con:
    con.executemany("delete from questions where id=?", ids)
    con.execute("delete from question_fp where qid not in (select id from questions)")
print("删后 questions:", con.execute("select count(*) from questions").fetchone()[0])
# 3) 重算卷计数
with con:
    con.execute("""update resources set question_count=(select count(*) from questions q where q.resource_id=resources.id),
      answer_count=(select count(*) from questions q where q.resource_id=resources.id and q.has_answer=1)""")
# 4) 空卷
empty = [r['id'] for r in con.execute("select id from resources where question_count=0")]
print("空卷:", len(empty))
size = 0
for rid in empty:
    d = os.path.join(r"E:\jin\netclass\data\media", str(rid))
    if os.path.isdir(d):
        size += sum(os.path.getsize(os.path.join(a,f)) for a,_,fs in os.walk(d) for f in fs)
print("空卷媒体 %.1f MB" % (size/1048576.0))
with con:
    con.executemany("delete from resources where id=?", [(i,) for i in empty])
for rid in empty:
    d = os.path.join(r"E:\jin\netclass\data\media", str(rid))
    if os.path.isdir(d): shutil.rmtree(d, ignore_errors=True)
print("resources:", con.execute("select count(*) from resources").fetchone()[0])
print("孤儿题:", con.execute("select count(*) from questions where resource_id not in (select id from resources)").fetchone()[0])
con.close()
