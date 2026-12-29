# -*- coding: utf-8 -*-
import db, csv
with db.db() as c:
    d=c.execute('select count(*) from questions q join _absorb_bak b on b.qid=q.id where coalesce(q.stem,"")<>coalesce(b.stem,"") or coalesce(q.answer,"")<>coalesce(b.answer,"") or coalesce(q.analysis,"")<>coalesce(b.analysis,"") or coalesce(q.options,"[]")<>coalesce(b.options,"[]")').fetchone()[0]
print('回滚后仍不一致题数', d)
print('简介', db.q1('select substr(stem,1,40) s from questions where id=1265448')['s'])
