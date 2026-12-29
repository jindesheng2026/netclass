# -*- coding: utf-8 -*-
"""第2步：修正非选择题被错填成 A–E 的答案
1) 题干带选项文本(A．B．) -> 改 choice，答案保留（答案有效）
2) 题干无选项文本 -> 答案清空、has_answer=0（无法验证，留着会判错）
3) judge -> 清空
"""
import sqlite3, json, gzip, time, os
DB = r"E:\jin\netclass\data\app.db"
BK = r"E:\jin\netclass\data\backup\_ansletter_20261206.jsonl.gz"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
LETTER = ("trim(coalesce(q.answer,''))<>'' AND "
          "replace(replace(replace(replace(replace(upper(trim(q.answer)),'A',''),'B',''),'C',''),'D',''),'E','')=''")
HAS_OPT = ("((instr(q.stem,'A．')>0 OR instr(q.stem,'A.')>0 OR instr(q.stem,'A、')>0 OR instr(q.stem,'A:')>0)"
           " AND (instr(q.stem,'B．')>0 OR instr(q.stem,'B.')>0 OR instr(q.stem,'B、')>0 OR instr(q.stem,'B:')>0))")
BASE = "q.qtype IN ('solve','fill','judge') AND COALESCE(q.has_answer,0)=1 AND " + LETTER
rows = con.execute("select q.id,q.resource_id,q.qtype,q.answer,q.has_answer,"
                   " CASE WHEN %s THEN 1 ELSE 0 END hasopt from questions q where %s" % (HAS_OPT, BASE)).fetchall()
print("待处理 %d 题" % len(rows))

os.makedirs(os.path.dirname(BK), exist_ok=True)
t0 = time.time()
with gzip.open(BK, 'wt', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(dict(r), ensure_ascii=False) + "\n")
print("备份 %s %.1f MB %.0fs" % (BK, os.path.getsize(BK)/1048576.0, time.time()-t0))

to_choice = [r['id'] for r in rows if r['hasopt'] == 1 and r['qtype'] != 'judge']
to_blank = [r['id'] for r in rows if not (r['hasopt'] == 1 and r['qtype'] != 'judge')]
print("改 choice：%d ｜ 清空答案：%d" % (len(to_choice), len(to_blank)))

t0 = time.time()
with con:
    for i in range(0, len(to_choice), 900):
        ch = to_choice[i:i+900]
        con.execute("UPDATE questions SET qtype='choice' WHERE id IN (%s)" % ','.join('?'*len(ch)), ch)
    for i in range(0, len(to_blank), 900):
        ch = to_blank[i:i+900]
        con.execute("UPDATE questions SET answer='', has_answer=0, analysis=CASE WHEN analysis IS NULL THEN '' ELSE analysis END WHERE id IN (%s)" % ','.join('?'*len(ch)), ch)
print("写库完成 %.1fs" % (time.time()-t0))
r = con.execute("select count(*) from questions q where " + BASE).fetchone()[0]
print("残留纯字母答案的非选择题：", r)
con.close()
