# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('=== 答案空 且 pickable=1 的 has_answer 分布 ===')
for r in con.execute("""SELECT has_answer, COUNT(*) c FROM questions
                        WHERE (answer IS NULL OR TRIM(answer)='') AND pickable=1
                        GROUP BY has_answer"""):
    print('   has_answer=%s → %d' % (r[0], r[1]))
print('=== has_answer=1 总体 vs answer 空 ===')
print('   has_answer=1 总数', con.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0])
print('   has_answer=1 但 answer 空', con.execute(
    "SELECT COUNT(*) FROM questions WHERE has_answer=1 AND (answer IS NULL OR TRIM(answer)='')").fetchone()[0])
print('=== 池内 has_answer=1 且答案空 ===')
print('   ', con.execute("""SELECT COUNT(*) FROM questions WHERE has_answer=1 AND pickable=1
                          AND (answer IS NULL OR TRIM(answer)='')""").fetchone()[0])
print('=== 池内答案非空 ===', con.execute(
    "SELECT COUNT(*) FROM questions WHERE pickable=1 AND TRIM(COALESCE(answer,''))<>''").fetchone()[0])
print('=== 解析非空 但答案空 且 在池 ===', con.execute("""SELECT COUNT(*) FROM questions
    WHERE pickable=1 AND (answer IS NULL OR TRIM(answer)='') AND TRIM(COALESCE(analysis,''))<>''""").fetchone()[0])
