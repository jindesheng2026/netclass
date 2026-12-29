# -*- coding: utf-8 -*-
"""rid739533 一卷 B06 字符反向映射 dry-run 原型（不改库）。"""
import sqlite3, os, csv, re, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
RID=739533
rows=con.execute("SELECT id,seq,qtype,stem,options,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq",(RID,)).fetchall()
print('rid',RID,'题数',len(rows))
# 字符上下文采样
ctx=collections.Counter()
for q in rows:
    for f in ('stem','analysis','options'):
        for ch in (q[f] or ''):
            if ch in 'íìîï£³ÄÅ´': ctx[ch]+=1
print('字符计数:',dict(ctx))
# 映射（dry）
def map_text(t):
    if not t: return t
    s=t
    s=s.replace('ì','{').replace('î','}').replace('í','').replace('ï','')
    s=s.replace('£','≤')  # ³ 有上标/≥歧义，先不动
    return s
out=os.path.join(EXP,f'_r105_P2原型映射dry_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','seq','qtype','字段','旧文','映射后'])
    for q in rows[:20]:
        for fld in ('stem','analysis'):
            old=q[fld] or ''
            if any(c in old for c in 'íìîï£³ÄÅ'):
                w.writerow([q['id'],q['seq'],q['qtype'],fld,old.replace('\n',' ⏎ '),map_text(old).replace('\n',' ⏎ ')])
print('对照 ->',out)
# 打印前 6 条题干映射前后
for q in rows[:6]:
    old=q['stem'] or ''
    print('\n#%s seq%s 前: %s'%(q['id'],q['seq'],re.sub(r'\s+',' ',old)[:120]))
    print('        后: %s'%re.sub(r'\s+',' ',map_text(old))[:120])
con.close()
