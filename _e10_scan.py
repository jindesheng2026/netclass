# -*- coding: utf-8 -*-
"""答案错配形态全库扫描（只读）：
A 单个对错符号（√/×/对/错）却挂在求解类题干上
B 多个裸数字串（如 "6 8 85"）挂在应用题上
"""
import re
import sqlite3
import sys

sys.path.insert(0, '.')
import config

c = sqlite3.connect(config.DB_PATH, timeout=30)
c.execute('PRAGMA busy_timeout=900000')

TOT = c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]

A = re.compile(r'^[√×✓✗对错]{1,3}$')
B = re.compile(r'^[\d\.]{1,6}(\s+[\d\.]{1,6}){2,}$')
SOLVE = re.compile(r'(多少|几[个只人元米千克时分]|求|几分之几|多少元|几倍)')


def run(name, pred, sql):
    rows = c.execute(sql).fetchall()
    hits = [r for r in rows if pred(r[3] or '', r[4] or '', r[5] or '')]
    print('\n== %s：%d 条（占全库 %.3f%%）' % (name, len(hits), 100.0 * len(hits) / TOT))
    for r in hits[:8]:
        qid, rid, seq, answer, stem, qtype = r[:6]
        print('  #%s 卷%s seq%s [%s] 答案=%s' % (qid, rid, seq, qtype, repr(answer)[:40]))
        print('     题干=%s' % (stem or '')[:70].replace('\n', ' '))
    return len(hits)


SQL = ("SELECT id,resource_id,seq,answer,stem,qtype FROM questions "
       "WHERE has_answer=1 AND answer IS NOT NULL AND answer<>'' LIMIT 200000")

a = run('A 对错符号挂求解题', lambda ans, stem, q: bool(A.match(ans.strip())) and (
        q == 'solve' or bool(SOLVE.search(stem))), SQL)
b = run('B 多裸数挂应用题', lambda ans, stem, q: bool(B.match(ans.strip())) and bool(SOLVE.search(stem)), SQL)

# 只看这两类的总量口径，不被 LIMIT 影响
n_a = c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1 AND "
                "answer IN ('√','×','✓','✗','对','错')").fetchone()[0]
n_b = c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=1 AND "
                "answer GLOB '*[0-9] [0-9] [0-9]*'").fetchone()[0]
print('\n粗口径：对错符号答案 %d 条；含≥3 个裸数答案 %d 条' % (n_a, n_b))
print('扫描分母：全库 %d 题' % TOT)
