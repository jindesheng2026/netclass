# -*- coding: utf-8 -*-
import sys, json, sqlite3, csv
sys.path.insert(0, r'E:\jin\netclass')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

try:
    r = conn.execute("select id, resource_id, json_array_length(images) n from questions "
                     "where images not in ('[]','','null') order by n desc limit 8").fetchall()
    print('清理后元素数最多的8题:')
    for qid, rid, n in r:
        print('  #%d 卷%d %d 张' % (qid, rid, n))
except Exception as e:
    print('json_array_length 不可用:', e)

print('images非空题:', conn.execute("select count(*) from questions where images not in ('[]','','null')").fetchone()[0])
print('备份行:', conn.execute('select count(*) from _imgs_array_bak').fetchone()[0])
print('删除元素合计:', conn.execute('select sum(n_before-n_after) from _imgs_array_bak').fetchone()[0])
print('备份里变空(应为0):', conn.execute('select count(*) from _imgs_array_bak where n_after=0').fetchone()[0])
print('池量:', conn.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('formula_lost_hint:', conn.execute("select count(*) from quality_flags where flag='formula_lost_hint' and active=1").fetchone()[0])
print('fig_orphan:', conn.execute("select count(*) from quality_flags where flag='fig_orphan' and active=1").fetchone()[0])

# 台账
rows = conn.execute("select qid,rid,n_before,n_after,at from _imgs_array_bak order by (n_before-n_after) desc").fetchall()
p = r'E:\jin\netclass\data\export\images脏数组清洗台账_20261212.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', '原元素数', '清理后', '删掉', '类型', '时间'])
    for qid, rid, nb, na, at in rows:
        if nb < 0:
            w.writerow([qid, rid, '', na, '', '坏JSON修复', at])
        else:
            w.writerow([qid, rid, nb, na, nb - na, '删冗余元素' if nb - na else '无变化', at])
print('台账', len(rows), '->', p)
