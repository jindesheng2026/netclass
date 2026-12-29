# -*- coding: utf-8 -*-
"""P2a：B04 题干残留引流 dry-run，复用 P1 行内抠除逻辑。不改库。"""
import sqlite3, os, csv, re, datetime
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
TRAIL=[
 re.compile(r'(初中同步资料|小学初中同步课程|小学初中资料|初中同步课程|同步资料|深圳中考升学资讯)[^\n。；;]*?(微信|加微|微|QQ)[:：]?\s*[A-Za-z0-9]*'),
 re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'),
 re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'初中同步资料请加微信[:：]?\s*\d*'),
 re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
 re.compile(r'加微信[:：]?\s*\d*'),
 re.compile(r'加微[:：]?\s*\d*'),
 re.compile(r'微信[:：]?\s*\d{5,}'),
 re.compile(r'QQ[:：]?\s*\d{5,}'),
 re.compile(r'第\s*\d+(?:\s*\d+)?\s*页\s*[，,]\s*共\s*\d+(?:\s*\d+)?\s*页[^\n。；;]*'),
 re.compile(r'密封线|装订线'),
]
RESIDUAL=re.compile(r'第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页|同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d')
def clean(text):
    out,drops,hold=[],[],[]
    for line in (text or '').split('\n'):
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESIDUAL.search(nl):
            hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': drops.append(('空行','')); continue
        if nl!=line: drops.append(('引流片段',line.strip()[:60]))
        out.append(nl)
    res='\n'.join(out); res=re.sub(r'\n{3,}','\n\n',res)
    return res,drops,hold

ids=[]
for r in csv.DictReader(open(DET,encoding='utf-8-sig')):
    if r['在池']=='是' and r['桶码']=='B04_题干水印广告': ids.append(int(r['题目id']))
print('B04 在池',len(ids))
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
out=os.path.join(EXP,f'_r105_P2a_B04剥离dry_{TODAY}.csv')
hold_out=os.path.join(EXP,f'_r105_P2a_B04转回源_{TODAY}.csv')
n=0; hold_rows=[]; empty=[]; changed=0
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','字段','删除项','旧文','新文'])
    for qid in ids:
        q=c.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
        if not q: continue
        ns,ds,hh=clean(q['stem'])
        if hh: hold_rows.append((qid,'stem',' || '.join(hh)))
        if ds:
            changed+=1
            w.writerow([qid,'stem',' | '.join(f'{k}:{v}' for k,v in ds),(q['stem'] or '').replace('\n',' ⏎ '),ns.replace('\n',' ⏎ ')])
            if len(re.sub(r'\s|【IMG:[^】]*】','',ns))<6: empty.append((qid,ns[:40]))
with open(hold_out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','字段','剥离不干净行(转回源)'])
    for x in hold_rows: w.writerow(x)
print('可剥改动题',changed,'转回源',len(hold_rows),'删空风险',len(empty))
print(out); print(hold_out)
for e in empty: print('  空风险',e)
c.close()
