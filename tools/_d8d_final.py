import sqlite3, sys, json, io
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
cat = json.load(io.open(r'E:\jin\netclass\data\unit_catalog.json', encoding='utf-8'))
print('--- 组卷池命中测试（模拟 app 的过滤条件）---')
hit = c.execute("""SELECT COUNT(*) FROM resources WHERE id BETWEEN 738903 AND 738917
                   AND dup_of IS NULL AND COALESCE(parse_status,'')<>'notpaper'""").fetchone()[0]
print('15 卷进池:', hit)
print('--- 版本 × 册次 与教材目录键是否对得上 ---')
for rid in (738903, 738905, 738906, 738907, 738917):
    r = c.execute('SELECT edition,book_term FROM resources WHERE id=?', (rid,)).fetchone()
    key = '数学|%s|七年级|%s' % (r['edition'], r['book_term'])
    n = sum(1 for k in cat if k.startswith(key + '|'))
    print(' %d %-14s %s 目录章数=%d' % (rid, r['edition'], r['book_term'], n))
print('--- 选一道可抽题，确认能渲染（图/答案齐）---')
q = c.execute("""SELECT id,seq,has_answer,pickable,length(stem) ls,images FROM questions
                 WHERE resource_id=738916 AND pickable=1 ORDER BY seq LIMIT 3""").fetchall()
for r in q: print(' #%d 第%s题 答案=%d 可抽=%d 题干%d字 图=%s' % (r['id'], r['seq'], r['has_answer'], r['pickable'], r['ls'], (r['images'] or '')[:40]))
print('--- 最终总量 ---')
print(' 题:', c.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
      ' 可抽:', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
