# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='qtype_misjudge' AND q.pickable=1 ORDER BY q.id""").fetchall()
JUDGE=re.compile(u"判断|对错|√|×|正确|错误|真|假")
for r in rows:
    s=r["stem"] or ""; a=(r["answer"] or "").strip()
    is_judge_stem=bool(re.search(u"判断对错|对的打|错的打|正确的是|错误的是|（\s*）\s*√|在括号里打",s))
    print("#%d [%s] rid=%s 判题型题干=%s ans=%s"%(r["id"],r["qtype"],r["rid"],is_judge_stem,repr(a[:12])))
    print("   S=%s"%s[:80].replace("\n"," "))
con.close()
