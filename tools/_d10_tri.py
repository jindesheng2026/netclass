# -*- coding: utf-8 -*-
"""三分类判定：学生版 / 教师版（含解析）/ 答案册
python tools/_d10_tri.py
输出 data/export/D10_卷三分类_20261210.csv + 控制台分布
"""
import os, re, csv, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

res = cur.execute("""SELECT id,name,subject,edition,book_term,question_count,answer_count FROM resources
 WHERE question_count>0""").fetchall()
agg = {}
for rid, n, ans, longa, shortstem in cur.execute("""SELECT resource_id,COUNT(*),SUM(has_answer),
   SUM(CASE WHEN length(coalesce(analysis,''))>15 THEN 1 ELSE 0 END),
   SUM(CASE WHEN length(coalesce(stem,''))<8 THEN 1 ELSE 0 END)
 FROM questions GROUP BY resource_id"""):
    agg[rid] = (n, ans or 0, longa or 0, shortstem or 0)

KW_ANS = re.compile(r'答案|解析|解答|参考答案|教师|详解|全解')
KW_STU = re.compile(r'学生|作业|练习|测试|试卷|专题')

rows = []
for rid, name, subj, we, bt, qc, ac in res:
    n, ans, longa, short = agg.get(rid, (0, 0, 0, 0))
    if n == 0:
        continue
    rate = ans / n
    aratio = longa / n
    kw = 'ans' if KW_ANS.search(name or '') else ('stu' if KW_STU.search(name or '') else '')
    raw = short / n            # 短题干占比（答案册特征）
    # 判定
    if n <= 3 and rate >= 0.8 and raw >= 0.5:
        cls = '答案册'
    elif rate >= 0.75 and aratio >= 0.35:
        cls = '教师版(带解析)'
    elif rate >= 0.75:
        cls = '教师版(纯答案)'
    elif rate >= 0.35:
        cls = '混合'
    else:
        cls = '学生版'
    rows.append([rid, name, subj, we, bt, qc, n, ans, round(rate, 3), round(aratio, 3), round(raw, 3), kw, cls])

wp = os.path.join(OUT, 'D10_卷三分类_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid', '卷名', '学科', '版本', '册次', '声明题数', '实际题数', '有答案数', '答案率', '解析率', '短题干率', '名称关键词', '分类'])
    w.writerows(rows)

print('卷数 %d' % len(rows))
print('分类分布', dict(collections.Counter(r[-1] for r in rows)))
print('按学科 × 分类：')
by = collections.defaultdict(collections.Counter)
for r in rows:
    by[r[2]][r[-1]] += 1
for s, c in sorted(by.items(), key=lambda x: -sum(x[1].values()))[:8]:
    print('  %-6s %s' % (s, dict(c)))
print('写出', wp)
con.close()
