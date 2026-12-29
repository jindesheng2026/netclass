# -*- coding: utf-8 -*-
"""全库扫描：题干以「解:/答案/分析/证明/【解法提示】」开头的题（答案段误入题目）"""
import os, sys, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

PATS = [
    ("解:", "stem LIKE '解:%' OR stem LIKE '解：%'"),
    ("答案", "stem LIKE '答案%' OR stem LIKE '【答案】%'"),
    ("答:", "stem LIKE '答:%' OR stem LIKE '答：%'"),
    ("分析", "stem LIKE '分析%' OR stem LIKE '解析:%' OR stem LIKE '解析：%'"),
    ("证明", "stem LIKE '证明:%' OR stem LIKE '证明：%'"),
    ("解法提示", "stem LIKE '【解法提示】%' OR stem LIKE '解法提示%'"),
    ("点评/思路", "stem LIKE '点评%' OR stem LIKE '思路%' OR stem LIKE '【点睛】%'"),
]
tot = 0
for name, cond in PATS:
    n = cur.execute("SELECT COUNT(*) FROM questions WHERE " + cond).fetchone()[0]
    vols = cur.execute("SELECT COUNT(DISTINCT resource_id) FROM questions WHERE " + cond).fetchone()[0]
    print('%-8s %6d 题  %5d 卷' % (name, n, vols))
    tot += n
print('合计（有重叠）', tot)

print('\n=== 这些题的可抽状态 ===')
cond_all = " OR ".join("(%s)" % c for _, c in PATS)
for row in cur.execute("""SELECT has_answer, pickable, COUNT(*) FROM questions WHERE """ + cond_all + " GROUP BY 1,2").fetchall():
    print('  has_answer=%s pickable=%s -> %d' % row)

print('\n=== TOP15 卷 ===')
for row in cur.execute("""SELECT resource_id, COUNT(*) n FROM questions WHERE """ + cond_all +
                       " GROUP BY 1 ORDER BY n DESC LIMIT 15").fetchall():
    nm = cur.execute("SELECT name FROM resources WHERE id=?", (row[0],)).fetchone()
    print('  %6d  %3d 题  %s' % (row[0], row[1], (nm or ['?'])[0][:60]))

print('\n=== 「解:」开头但内部又出现新题号/新题干的混合体 ===')
n_mix = cur.execute("""SELECT COUNT(*) FROM questions WHERE (stem LIKE '解:%' OR stem LIKE '解：%')
   AND (stem LIKE '%第%天%' OR stem LIKE '%【例%' OR stem LIKE '%例%】%' OR stem LIKE '%题型%')""").fetchone()[0]
print('  疑似混合:', n_mix)
con.close()
