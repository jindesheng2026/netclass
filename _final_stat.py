# -*- coding: utf-8 -*-
import db
with db.db() as c:
    d=c.execute('''select count(*) from questions q join _absorb_bak b on b.qid=q.id
        where coalesce(q.stem,"")<>coalesce(b.stem,"") or coalesce(q.answer,"")<>coalesce(b.answer,"")
           or coalesce(q.analysis,"")<>coalesce(b.analysis,"") or coalesce(q.options,"[]")<>coalesce(b.options,"[]")''').fetchone()[0]
    s=c.execute('''select count(*) from questions q join _absorb_bak b on b.qid=q.id where coalesce(q.stem,"")<>coalesce(b.stem,"")''').fetchone()[0]
    print('净更新题', d, '其中题干变', s)
    print('pickable', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
