# -*- coding: utf-8 -*-
import json, re, sqlite3
DB = r'E:\jin\netclass\data\app.db'
bak = json.load(open(r'E:\jin\netclass\data\backup\题干水印扩面_20261208_164737.json', encoding='utf-8'))
print('备份条数', len(bak))
con = sqlite3.connect(DB)
short = []
mx = 0
mn = 10 ** 9
for x in bak:
    row = con.execute('SELECT stem FROM questions WHERE id=?', (x['qid'],)).fetchone()
    new = row[0] if row else ''
    mx = max(mx, len(new))
    mn = min(mn, len(new))
    if len(new) < 14:
        short.append((x['qid'], new))
print('摘后长度 min %d / max %d' % (mn, mx))
print('少于 14 字的 %d 条：' % len(short))
for q, s in short:
    print('  #%s  %r' % (q, s[:80]))
# 全库残留水印类图标记
n = 0
for r in con.execute("SELECT id, stem FROM questions WHERE stem LIKE ?", ('%【IMG:%',)):
    pass
print('done')
