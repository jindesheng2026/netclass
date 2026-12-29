# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import db

QID = 2246981
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r = c.execute("""select q.id,q.resource_id,q.seq,r.name,r.path,r.ext,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images
                     from questions q join resources r on r.id=q.resource_id where q.id=?""", (QID,)).fetchone()
print('#%d rid=%s seq=%s' % (r[0], r[1], r[2]))
print('卷:', r[3])
print('路径:', r[4], '| ext', r[5])
print('qtype:', r[6])
print('\n--- stem ---\n' + (r[7] or ''))
print('\n--- options ---\n' + (r[8] or ''))
print('\n--- answer ---\n' + (r[9] or ''))
print('\n--- analysis ---\n' + (r[10] or '')[:900])
print('\n--- images ---\n' + (r[11] or ''))

media = r'E:\jin\netclass\data\media\%s' % r[1]
print('\n媒体目录:', media, '存在' if os.path.isdir(media) else '【不存在】')
if os.path.isdir(media):
    fs = os.listdir(media)
    print('  文件数', len(fs))
    for f in fs[:40]:
        print('   ', f, os.path.getsize(os.path.join(media, f)))
# 卷内全部题的 images 与 stem 里的 IMG
rows = c.execute("select id,seq,qtype,stem,images from questions where resource_id=? order by seq", (r[1],)).fetchall() if False else None
