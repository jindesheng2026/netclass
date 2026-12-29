# -*- coding: utf-8 -*-
import sqlite3, os, re, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
# £ 全库语境
rows=con.execute("SELECT id,stem,analysis FROM questions WHERE stem LIKE '%£%' OR analysis LIKE '%£%'").fetchall()
print('£ 全库题数',len(rows))
ctx=collections.Counter()
for r in rows:
    t=(r['stem'] or '')+(r['analysis'] or '')
    for m in re.finditer(r'.{0,6}£.{0,6}',t):
        c=m.group()
        if '英镑' in c or '英镑' in t: ctx['货币英镑']+=1
        elif re.search(r'[0-9a-zA-Z]\s*£\s*[0-9a-zA-Z]',c): ctx['不等式两侧']+=1
        else: ctx['其他']+=1
print('£ 语境',dict(ctx))
# ³ 上下文：上标(前为字母/数字) vs 比较(前为汉字/∴/空格)
rows2=con.execute("SELECT id,stem,analysis FROM questions WHERE stem LIKE '%³%' OR analysis LIKE '%³%'").fetchall()
print('³ 全库题数',len(rows2))
cat=collections.Counter()
for r in rows2:
    t=(r['stem'] or '')+(r['analysis'] or '')
    for m in re.finditer(r'(.)³',t):
        prev=m.group(1)
        if prev.isalpha() or prev.isdigit(): cat['上标(字母/数字前)']+=1
        else: cat['比较位(非字母前)']+=1
print('³ 位置',dict(cat))
con.close()
