# -*- coding: utf-8 -*-
import db
with db.db() as c:
    n=c.execute('select count(*) from questions q join _absorb_bak b on b.qid=q.id').fetchone()[0]
    d=c.execute('''select count(*) from questions q join _absorb_bak b on b.qid=q.id where coalesce(q.stem,"")=coalesce(b.stem,"") and coalesce(q.answer,"")=coalesce(b.answer,"")''').fetchone()[0]
print('bak题',n,'已恢复原值(题干+答案均同)',d,'仍差异',n-d)
