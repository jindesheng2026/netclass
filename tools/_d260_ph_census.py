# -*- coding: utf-8 -*-
"""占位题干 4,034 条的现状：能不能删、是不是答案唯一载体"""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

print('=== 总体分布 ===')
for r in con.execute("""
SELECT pickable, has_answer,
       SUM(CASE WHEN trim(coalesce(answer,''))='' THEN 1 ELSE 0 END) ans_empty,
       COUNT(*) n
FROM questions WHERE stem LIKE '（题干缺失%' GROUP BY pickable, has_answer
"""):
    print('  pickable=%s has_answer=%s 答案空%d / 共%d' % (r['pickable'], r['has_answer'], r['ans_empty'], r['n']))

n_vol = con.execute("SELECT COUNT(DISTINCT resource_id) FROM questions WHERE stem LIKE '（题干缺失%'").fetchone()[0]
print('\n涉及卷数: %d' % n_vol)

print('\n=== 每卷内部：有真题干题 vs 占位题 ===')
rows = con.execute("""
SELECT resource_id rid,
  SUM(CASE WHEN stem LIKE '（题干缺失%' THEN 0 ELSE 1 END) real_n,
  SUM(CASE WHEN stem LIKE '（题干缺失%' THEN 1 ELSE 0 END) ph_n
FROM questions GROUP BY resource_id HAVING ph_n > 0 ORDER BY ph_n DESC LIMIT 12
""").fetchall()
for r in rows:
    nm = con.execute('SELECT name FROM resources WHERE id=?', (r['rid'],)).fetchone()
    print('  %-7s 真题干%3d 占位%3d  %s' % (r['rid'], r['real_n'], r['ph_n'], nm['name'][:38]))

print('\n=== 占位题答案样例 5 条 ===')
for r in con.execute("SELECT id,resource_id,seq,substr(coalesce(answer,''),1,40) a, substr(coalesce(analysis,''),1,30) an FROM questions WHERE stem LIKE '（题干缺失%' LIMIT 5"):
    print('  q%-9s rid%-7s seq%-3s ans=%r ana=%r' % (r['id'], r['resource_id'], r['seq'], r['a'], r['an']))
