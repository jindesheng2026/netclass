# -*- coding: utf-8 -*-
import sqlite3, os
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
r = c.execute("select * from resources where id=1112").fetchone()
print('卷1112:', r['name'])
for k in ('path','parse_status','question_count','answer_count','text_len','quality','stage','grade','subject','pickable' if 'pickable' in r.keys() else 'id'):
    try:
        print('  %-16s %s' % (k, r[k]))
    except Exception:
        pass
print('\n库内题：')
for q in c.execute("select id,seq,qtype,substr(stem,1,60) s,substr(options,1,70) o,substr(answer,1,20) a,has_answer,opts_bad,pickable,points from questions where resource_id=1112 order by seq"):
    print('  #%-6d seq=%-3d %s ha=%d ob=%d pk=%d pts=%s | %s | %s | ans=%s' %
          (q['id'], q['seq'], q['qtype'], q['has_answer'], q['opts_bad'], q['pickable'], q['points'], q['s'], q['o'], q['a']))

print('\n同目录同源候选（含答案）：')
d = os.path.dirname(r['path'])
for f in sorted(os.listdir(d)):
    if '质量检测' in f or '2022' in f and '初三' in f:
        print('   ', f)
c.close()
