# -*- coding: utf-8 -*-
"""P2a hold / 误报清单导出。"""
import sqlite3, os, csv, re, datetime
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
DET=os.path.join(EXP,f'_r105_G7病害明细_{TODAY}.csv')
TRAIL=[
 re.compile(r'(初中同步资料|小学初中同步课程|小学初中资料|初中同步课程|同步资料|深圳中考升学资讯)[^\n。；;]*?(微信|加微|微|QQ)[:：]?\s*[A-Za-z0-9]*'),
 re.compile(r'更多小学初中资料联系微信[:：]?\s*\d*'), re.compile(r'小学初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'初中同步资料请加微信[:：]?\s*\d*'), re.compile(r'初中同步课程联系微信[:：]?\s*\d*'),
 re.compile(r'更多深圳中考升学资讯[^\n。；;]*?微信[:：]?\s*[A-Za-z0-9]+'),
 re.compile(r'加微信[:：]?\s*\d*'), re.compile(r'加微[:：]?\s*\d*'),
 re.compile(r'微信[:：]?\s*\d{5,}'), re.compile(r'QQ[:：]?\s*\d{5,}'),
 re.compile(r'第\s*\d+(?:\s*\d+)?\s*页\s*[，,]\s*共\s*\d+(?:\s*\d+)?\s*页[^\n。；;]*'),
 re.compile(r'(微信|加微|微|QQ|信)[:：]?\s*\d{5,}'), re.compile(r'密封线|装订线'),
]
RESID=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d|第\s*\d+\s*页|QQ[:：]?\s*\d|(?<![0-9码脚])页(?![码面脚])')
def clean(t):
    out,hold=[],[]
    for line in (t or '').split('\n'):
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        if RESID.search(nl): hold.append(line.strip()[:60]); out.append(line); continue
        if nl=='': continue
        out.append(nl)
    return '\n'.join(out),hold
ids=[int(r['题目id']) for r in csv.DictReader(open(DET,encoding='utf-8-sig')) if r['在池']=='是' and r['桶码']=='B04_题干水印广告']
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
written={r['id'] for r in con.execute("SELECT id FROM _r99_bak WHERE ts IN ('20261216_211527','20261216_211608')")}
hold=[]; mis=[]
for qid in ids:
    q=con.execute("SELECT resource_id,seq,qtype,stem FROM questions WHERE id=?",(qid,)).fetchone()
    ns,hh=clean(q['stem'] or '')
    if hh: hold.append((qid,q['resource_id'],q['seq'],q['qtype'],' || '.join(hh)))
    elif ns==(q['stem'] or '') and qid not in written: mis.append((qid,q['resource_id'],q['seq'],q['qtype'],re.sub(r'\s+',' ',q['stem'] or '')[:80]))
h=os.path.join(EXP,f'_r105_P2a_B04转回源_{TODAY}.csv')
m=os.path.join(EXP,f'_r105_P2a_B04判据误报_{TODAY}.csv')
with open(h,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','rid','seq','qtype','残留行(转回源)']); w.writerows(hold)
with open(m,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','rid','seq','qtype','题干摘要(判据误报-正常)']); w.writerows(mis)
print('hold',len(hold),'误报',len(mis)); print(h); print(m)
con.close()
