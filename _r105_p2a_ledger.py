# -*- coding: utf-8 -*-
"""P2a 回扫：本批 56 题新值残留检查 + 台账导出。"""
import sqlite3, os, csv, re, datetime
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
BAK=os.path.join(ROOT,'data','app.db')
# 取本批两个 ts 的备份
ts1='20261216_211527'; ts2='20261216_211608'
rows=con.execute("SELECT id,field,old,new,ts FROM _r99_bak WHERE ts IN (?,?) ORDER BY id",(ts1,ts2)).fetchall()
RESID=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d|QQ[:：]?\s*\d|第\s*\d+\s*页|(?<![0-9码脚])页(?![码面脚])')
resid=[]; ledger=[]
for r in rows:
    q=con.execute("SELECT resource_id,seq,qtype,stem FROM questions WHERE id=?",(r['id'],)).fetchone()
    now=q['stem'] if r['field']=='stem' else None
    if RESID.search(now or ''): resid.append((r['id'],re.sub(r'\s+',' ',now)[:80]))
    ledger.append((r['id'],q['resource_id'],q['seq'],q['qtype'],'B04_题干水印广告',r['field'],'已剥离引流',re.sub(r'\s+',' ',(r['old'] or ''))[:60],re.sub(r'\s+',' ',(now or ''))[:60]))
print('本批写库',len(rows),'回扫残留',len(resid))
for x in resid: print('  残留',x)
out=os.path.join(EXP,f'_r105_P2a_B04剥离台账_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','rid','seq','qtype','桶码','字段','处置','旧文摘要','新文摘要'])
    w.writerows(ledger)
# hold + 误报清单
det=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
print('台账 ->',out)
con.close()
