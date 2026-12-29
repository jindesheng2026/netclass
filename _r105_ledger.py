# -*- coding: utf-8 -*-
"""P1 收尾：回扫已写题残留引流；生成本轮处置台账 CSV。"""
import sqlite3, os, csv, re, datetime
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
TRAIL=re.compile(r'微信[:：]?\s*\d{5,}|资料联系|同步课程|同步资料|升学资讯|加微|第\s*\d+\s*页\s*[，,]\s*共\s*\d+\s*页')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
# 本轮备份记录
baks=cur.execute("SELECT id,field,old,new,ts FROM _r99_bak WHERE ts IN ('20261216_204555','20261216_204648') ORDER BY id").fetchall()
print('本轮备份字段数', len(baks), '涉及题', len({b['id'] for b in baks}))
# 回扫这些题当前值是否仍残留
resid=[]
for b in baks:
    row=cur.execute(f"SELECT {b['field']} v FROM questions WHERE id=?",(b['id'],)).fetchone()
    if row and TRAIL.search(row['v'] or ''): resid.append((b['id'],b['field']))
print('已写题仍残留引流', len(resid), resid[:10])

# 明细桶映射
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
bucket={}
for r in csv.DictReader(open(DET,encoding='utf-8-sig')):
    bucket[int(r['题目id'])]=r['桶码']
# hold 清单
HOLD=os.path.join(EXP,f'_r105_P1转回源剥离不干净_{TODAY}.csv')
hold={int(r['题目id']):r['剥离不干净行(转回源)'] for r in csv.DictReader(open(HOLD,encoding='utf-8-sig'))}

out=os.path.join(EXP,f'_r105_P1剥离处置台账_{TODAY}.csv')
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','桶码','处置','字段','说明'])
    done={}
    for b in baks:
        done.setdefault(b['id'],[]).append(b['field'])
    for qid,fields in sorted(done.items()):
        w.writerow([qid,bucket.get(qid,''),'已自动剥离','/'.join(fields),'引流/页码/栏目行已清除，旧值入 _r99_bak'])
    for qid,note in sorted(hold.items()):
        w.writerow([qid,bucket.get(qid,''),'转回源','stem/analysis',note[:80]])
con.close()
print('台账', out)
