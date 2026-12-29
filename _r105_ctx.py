# -*- coding: utf-8 -*-
import sqlite3, os, csv, collections, re
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
p='data/export/_r105_B06分型_20261216.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
TARGET=set('ìíîï£çæöèøéùëûêúÄÅ')
ctx=collections.defaultdict(list)
for r in rows:
    q=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(r['id'],)).fetchone()
    for fld,txt in [('s',q['stem']),('a',q['analysis'])]:
        txt=txt or ''
        for i,ch in enumerate(txt):
            if ch in TARGET and len(ctx[ch])<6:
                ctx[ch].append((r['id'],fld,re.sub(r'\s+',' ',txt[max(0,i-10):i+11])))
for ch in sorted(ctx):
    print('='*6,f'U+{ord(ch):04X}',repr(ch))
    for qid,f,c in ctx[ch]: print('  ',qid,f,c)
con.close()
