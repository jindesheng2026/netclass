# -*- coding: utf-8 -*-
"""P2a 复核：未命中 40 题形态 + 82 题新文残留扫描。不改库。"""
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
 re.compile(r'密封线|装订线'),
]
def clean(text):
    out=[]
    for line in (text or '').split('\n'):
        nl=line
        for p in TRAIL: nl=p.sub(' ',nl)
        nl=re.sub(r'[ \t]{2,}',' ',nl).strip(' ，,、；;')
        out.append(nl)
    return '\n'.join(out)
ids=[int(r['题目id']) for r in csv.DictReader(open(DET,encoding='utf-8-sig')) if r['在池']=='是' and r['桶码']=='B04_题干水印广告']
c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
RESID=re.compile(r'同步课程|同步资料|资料联系|升学资讯|加微|扫码|微信[:：]?\s*\d|第\s*\d+\s*页|QQ[:：]?\s*\d')
unhit=[]; resid=[]
for qid in ids:
    q=c.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    old=q['stem'] or ''; ns=clean(old)
    if ns==old: unhit.append((qid,re.sub(r'\s+',' ',old)[:110]))
    elif RESID.search(ns): resid.append((qid,re.sub(r'\s+',' ',ns)[:110]))
print('未命中引流',len(unhit),'| 新文仍残留',len(resid))
print('\n--- 未命中样例 ---')
for x in unhit[:20]: print('#%s %s'%x)
print('\n--- 新文残留 ---')
for x in resid[:20]: print('#%s %s'%x)
c.close()
