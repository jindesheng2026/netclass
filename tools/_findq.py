import sqlite3, json
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory=sqlite3.Row
for r in c.execute("""SELECT q.id,q.qtype,q.stem,q.options,q.answer,length(q.analysis) la,q.difficulty,r.name,r.grade,r.edition
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.stem LIKE '%平移和翻折是初中数学两种重要的图形变化%' LIMIT 3"""):
    d=dict(r)
    print('id',d['id'],'qtype',d['qtype'],'难度',d['difficulty'],'卷',d['name'][:40],'答案',(d['answer'] or '')[:30])
    print('  题干长度',len(d['stem']))
    print('  题干尾部:',repr(d['stem'][-60:]))
    print('  选项:',(d['options'] or '')[:300])
    print('  含IMG:', '【IMG' in (d['stem'] or '')+(d['options'] or ''))
    print()
