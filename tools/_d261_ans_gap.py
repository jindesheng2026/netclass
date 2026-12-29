# -*- coding: utf-8 -*-
"""D261：扫「卷名声称有答案、实际答案率<50%」的嫌疑卷"""
import sqlite3, sys, csv
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\D261_答案缺失嫌疑卷.csv'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

vols = list(con.execute("""
SELECT id, name, subject, category, question_count, answer_count
FROM resources
WHERE (name LIKE '%答案%' OR name LIKE '%解析%' OR name LIKE '%详解%')
  AND name NOT LIKE '%无答案%' AND name NOT LIKE '%不含答案%' AND name NOT LIKE '%无解析%'
  AND name NOT LIKE '%答案略%' AND name NOT LIKE '%暂无答案%'
  AND COALESCE(is_answer_key,0)=0
"""))
print('卷名声称有答案/解析的卷: %d' % len(vols))

recs = []
for v in vols:
    n, a = con.execute("""
        SELECT COUNT(*),
               SUM(CASE WHEN trim(coalesce(answer,''))<>'' THEN 1 ELSE 0 END)
        FROM questions WHERE resource_id=? AND stem NOT LIKE '（题干缺失%'""", (v['id'],)).fetchone()
    n = n or 0
    a = a or 0
    if n < 10:
        continue
    rate = a / n
    recs.append(dict(rid=v['id'], name=(v['name'] or '')[:48], subject=v['subject'],
                     category=v['category'], n=n, ans=a, rate=round(rate * 100, 1)))

low = [x for x in recs if x['rate'] < 50]
zero = [x for x in recs if x['ans'] == 0]
print('有效卷（题数>=10）: %d' % len(recs))
print('  答案率 <50%%: %d 卷（%d 题，其中答案 0 的 %d 卷）' % (
    len(low), sum(x['n'] for x in low), len(zero)))
for lo in (0, 10, 30, 50):
    print('  答案率 <%2d%%: %d 卷' % (lo, sum(1 for x in recs if x['rate'] < lo)))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(recs[0].keys()))
    w.writeheader(); w.writerows(sorted(low, key=lambda x: x['rate']))

print('\n最严重 12 卷:')
for x in sorted(low, key=lambda y: (y['rate'], -y['n']))[:12]:
    print('  %-7s %3d题 答%2d(%4.1f%%) %-4s %s' % (
        x['rid'], x['n'], x['ans'], x['rate'], x['subject'], x['name']))
print('\nCSV ->', OUT)
