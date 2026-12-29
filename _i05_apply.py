# -*- coding: utf-8 -*-
"""D442 执行：挖掉被填进空位的答案（副本互证通过者）"""
import re
import sqlite3
import unicodedata

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

IMG = re.compile(u'【IMG:[^】]*】')
STOP = set(['A', 'B', 'C', 'D', 'AB', 'AD', 'BC', 'CD', 'BD', 'AC', '对', '错', '计算', '证明', '解', '略', '答案', '无'])


def norm(v):
    v = IMG.sub('', v or '').strip()
    v = unicodedata.normalize('NFKC', v)
    v = re.sub(u'[\\s　]', '', v).strip(u'．。.,，;；:：')
    return v


def flat(t):
    t = IMG.sub(u'＃', t or '')
    return re.sub(u'[\\s　]', '', unicodedata.normalize('NFKC', t))


rows = cur.execute("select id,stem,answer from questions where qtype='fill' and answer is not null and answer<>'' "
                   "and stem is not null").fetchall()
cands, keymap = [], {}
for r in rows:
    a = norm(r['answer'])
    if len(a) < 1 or len(a) > 12 or a in STOP:
        continue
    f = flat(r['stem'])
    if f.count(a) == 0:
        keymap.setdefault(f, []).append(r['id'])
    else:
        m = list(re.finditer(u'[=＝][ 　]*(%s)' % re.escape(a), f))
        if m and f.count(a) == 1:
            cands.append((r['id'], m[-1].start(1), a, f, r['stem'], r['answer']))

cur.execute('drop table if exists _d442_bak')
cur.execute('create table _d442_bak(id integer primary key, answer text, stem_old text, stem_new text, peers text)')
ok = 0
for qid, pos, a, f, stem, ans in cands:
    stripped = f[:pos] + f[pos + len(a):]
    peers = keymap.get(stripped)
    if not peers:
        continue
    # 在原文 stem 上定位同一处（用图片占位还原后的指纹做锚：从答案前后的原文串定位）
    m = re.search(u'[=＝][ 　]*' + re.escape(a), stem)
    if not m:
        continue
    best = None
    for mm in re.finditer(u'[=＝][ 　]*' + re.escape(a), stem):
        best = mm
    if not best:
        continue
    s0, s1 = best.start(), best.end()
    new_stem = stem[:s1 - len(a)] + u'　' + stem[s1:]
    if new_stem == stem:
        continue
    cur.execute('insert into _d442_bak values(?,?,?,?,?)', (qid, ans, stem, new_stem, ','.join(map(str, peers[:4]))))
    cur.execute('update questions set stem=? where id=?', (new_stem, qid))
    ok += 1
con.commit()
print('挖空写库 %d 题' % ok)
print('在池命中', cur.execute('select count(*) from questions q join _d442_bak b on q.id=b.id where q.pickable=1').fetchone()[0])
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
for qid in (13669, 133461, 212184):
    r = cur.execute('select stem from questions where id=?', (qid,)).fetchone()
    print('#%s %r' % (qid, r[0][:110]))
con.close()
