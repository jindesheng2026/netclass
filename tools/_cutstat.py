# -*- coding: utf-8 -*-
u"""切碎型：题干以 A、 开头，且第 1 个选项以 B、 开头（说明 B 被当成选项起点，A 留在题干里）"""
import os, sys, sqlite3, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT id,resource_id,seq,stem,options FROM questions
                    WHERE pickable=1 AND substr(replace(stem,' ',''),1,2)='A、'""").fetchall()
hit = []
for r in rows:
    try:
        o = json.loads(r['options'] or '[]')
    except Exception:
        o = []
    if not isinstance(o, list) or not o:
        continue
    o0 = str(o[0]).replace(' ', '')
    # 选项第一项以 B/C 开头且够长：说明 B 被当成选项起点，A 段还留在题干里
    if o0[:1] in (u'B', u'C') and len(o0) > 6:
        hit.append((r['id'], r['resource_id'], (r['stem'] or '')[:30].replace('\n', ' '), str(o[0])[:24]))
n_paper = len(set(h[1] for h in hit))
print(u'切碎型 %d 条，涉及 %d 卷' % (len(hit), n_paper))
for h in hit[:12]:
    print(u'   #%s 卷%s | %s | opt1=%s' % h)
tag = {}
for h in hit:
    tag[h[1]] = tag.get(h[1], 0) + 1
top = sorted(tag.items(), key=lambda x: -x[1])[:12]
print(u'卷分布 top：', top)
print(u'全部卷号：' + ','.join(str(x) for x in sorted(tag)))
