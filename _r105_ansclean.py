# -*- coding: utf-8 -*-
import csv, os, re, sqlite3, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
BAD=set('ìíîïÄÅ£³�')
def imgs(s): return re.findall(r'【IMG:([^】]*)】',s or '')
def ans_clean(a):
    if not a: return False
    if imgs(a): return False
    if any(c in BAD for c in a): return False
    if re.search(r'故选|解析|分析|详解|答案：|微信|页\s*共',a): return False
    if len(a.strip())>20: return False
    return True
stat=collections.Counter(); clean=[]
for r in rows:
    d=con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    if not d: stat['缺失']+=1; continue
    st,an=d['stem'] or '',d['answer'] or ''
    sb=sum(c in BAD for c in st)
    if ans_clean(an):
        stat['答案干净']+=1
        clean.append((r['题目id'],r['资源id'],r['桶'],r['年级'],an[:30],st[:40]))
    elif sb>=3:
        stat['题干坏码答案散落']+=1
    else:
        stat['其他回源']+=1
print(dict(stat))
print('\n答案干净样例:')
for c in clean[:15]: print(c)
print('\n答案干净总数',len(clean))
con.close()
