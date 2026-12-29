# -*- coding: utf-8 -*-
r"""peek_health.py —— 抽验体检命中的几类，确认不是误报"""
import sqlite3, json, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
RE_LETTER = re.compile(r'^[A-H]$')

print('=== 1. 分值异常（102 卷 / 38922 题）===')
for r in c.execute("""select resource_id, count(*) n, group_concat(distinct score) scores
                      from questions where pickable=1 and (score<=0 or score>30) group by resource_id
                      order by n desc limit 5"""):
    print('  卷%-7d %4d题  score样本=%s' % (r[0], r[1], (r[2] or '')[:40]))

print('\n=== 2. 答案非法（4635 题）抽样 ===')
for r in c.execute("""select id,resource_id,seq,qtype,answer,substr(stem,1,40) s
                      from questions where pickable=1 and qtype in ('choice','multi')
                      and answer is not null and trim(answer)<>'' limit 200"""):
    a = (r['answer'] or '').strip()
    if not RE_LETTER.match(a):
        print('  #%-7d 卷%-7d ans=%-12r %s' % (r['id'], r['resource_id'], a[:12], (r['s'] or '').replace('\n', ' ')))
        if r['id'] > 9000000:
            break

print('\n=== 3. 选项含「故选/解析」（3132 题）抽样 ===')
n = 0
for r in c.execute("select id,resource_id,options,substr(stem,1,40) s from questions where pickable=1 limit 200000"):
    try:
        ol = [str(x) for x in json.loads(r['options'] or '[]')]
    except Exception:
        continue
    if any(('故选' in x) or ('解析' in x) for x in ol):
        print('  #%-7d 卷%-7d %s | opts=%s' % (r['id'], r['resource_id'], (r['s'] or '').replace('\n', ' '), str(ol)[:110]))
        n += 1
        if n >= 4:
            break
c.close()
