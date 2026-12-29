# -*- coding: utf-8 -*-
import sqlite3, os, csv, collections, re
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
p='data/export/_r105_B06分型_20261216.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
# 可疑字符：非中文/非常用字母数字/非常用标点
def sus(ch):
    o=ord(ch)
    if ch in '，。；：？！、（）“”‘’《》—…·％±×÷≈≤≥≥√∠△∴∵∈∪∩⊥∥∅': return False
    if 0x4E00<=o<=0x9FFF: return False
    if 0x30<=o<=0x39 or 0x41<=o<=0x5A or 0x61<=o<=0x7A: return False
    if ch in ' \n\t【】IMG:._-/#': return False
    return True
cp=collections.Counter(); fam=collections.defaultdict(collections.Counter)
for r in rows:
    q=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(r['id'],)).fetchone()
    txt=(q['stem'] or '')+(q['analysis'] or '')
    f=r['乱码族']
    for ch in txt:
        if sus(ch):
            cp[ch]+=1; fam[f][ch]+=1
print('=== 全局可疑字符码位（前40）===')
for ch,n in cp.most_common(40):
    print(f'U+{ord(ch):04X} {ch!r}  {n}')
print('\n=== FFFD 族 ===')
for ch,n in fam['FFFD'].most_common(): print(f'U+{ord(ch):04X} {ch!r} {n}')
con.close()
