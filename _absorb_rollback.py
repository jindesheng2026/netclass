# -*- coding: utf-8 -*-
"""回滚 _absorb_apply run 写入的题干/选项/答案/解析。
用法: python _absorb_rollback.py all | python _absorb_rollback.py <rid>"""
import sys, json, sqlite3, time
sys.path.insert(0, r'E:\jin\netclass')
import db

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    with db.db() as c:
        if arg == 'all':
            n = c.execute('select count(*) from _absorb_bak').fetchone()[0]
            c.execute('''UPDATE questions SET
                stem=(select stem from _absorb_bak b where b.qid=questions.id),
                options=(select options from _absorb_bak b where b.qid=questions.id),
                answer=(select answer from _absorb_bak b where b.qid=questions.id),
                analysis=(select analysis from _absorb_bak b where b.qid=questions.id)
                WHERE id IN (select qid from _absorb_bak)''')
        else:
            rid = int(arg)
            n = c.execute('select count(*) from _absorb_bak where rid=?', (rid,)).fetchone()[0]
            c.execute('''UPDATE questions SET
                stem=(select stem from _absorb_bak b where b.qid=questions.id),
                options=(select options from _absorb_bak b where b.qid=questions.id),
                answer=(select answer from _absorb_bak b where b.qid=questions.id),
                analysis=(select analysis from _absorb_bak b where b.qid=questions.id)
                WHERE id IN (select qid from _absorb_bak where rid=?)''', (rid,))
    print('回滚范围', arg, '涉及', n, '题')

main()
