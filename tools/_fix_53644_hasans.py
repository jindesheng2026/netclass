# -*- coding: utf-8 -*-
"""补答案后必须同步 has_answer=1，否则页面仍标「待补答案」、组卷仍抽不到"""
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
def show(tag):
    for r in con.execute("""SELECT seq, answer, has_answer, pickable FROM questions
                            WHERE resource_id=53644 AND seq IN (51,126,207,238) ORDER BY seq"""):
        print('  %-8s seq%-4d ans=%-6r has_answer=%s pickable=%s' % (tag, r[0], r[1], r[2], r[3]))
show('before')
con.execute("""UPDATE questions SET has_answer=1 WHERE resource_id=53644
               AND seq IN (51,126,207,238) AND TRIM(COALESCE(answer,''))<>''""")
con.commit()
show('after ')
print('\n53644 带答案题数(按 has_answer):',
      con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53644 AND has_answer=1').fetchone()[0])
print('53644 answer_count(按 answer 非空):',
      con.execute("SELECT COUNT(*) FROM questions WHERE resource_id=53644 AND TRIM(COALESCE(answer,''))<>''").fetchone()[0])
print('53644 pickable=1 且 has_answer=1:',
      con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53644 AND pickable=1 AND has_answer=1').fetchone()[0])
