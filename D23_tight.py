# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D23\D23_分层.csv',encoding='utf-8-sig')))
clean=[r for r in rows if r['cat']=='CLEAN_花括号待核']
hold=collections.Counter()
KEEP=[]
for r in clean:
    q=int(r['qid'])
    d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0] or '',d[1] or '',d[2] or ''
    reasons=[]
    # 答案半截：范围缺端值 / 空尾小问 / = ．
    if re.search(r'[<≤≥>]\s*$|=\s*[．。]?\s*$|\(\d+\)\s*[．。]?\s*$|³\s*$|£\s*$|=\s*$',ans.strip()): reasons.append('ANS_HALF')
    # 分式拍平：裸分数 数字/数字 或 数字 数字 换行错位（题干/答案）
    if re.search(r'\d\s*/\s*\d',stem+ans): reasons.append('FRAC_FLAT')
    # 页码/水印/知识点 在题干或解析
    if re.search(r'页\s*共|第\s*\d+\s*页|微信|93943383|【知识点】|【考点】|专题\s*\d|菁优|学而思',stem+ana): reasons.append('WATER')
    # 答案花括号解组缺 x 或 y（统计 x=/y= 出现）
    nx=len(re.findall(r'x\s*=',ans)); ny=len(re.findall(r'y\s*=',ans))
    if ('x' in ans.lower() or 'y' in ans.lower()) and nx==0 and ny==0: reasons.append('NO_XY')
    if reasons:
        for x in reasons: hold[x]+=1
    else:
        KEEP.append(q)
print("HOLD 原因",dict(hold))
print("KEEP_CAND",len(KEEP))
print(KEEP[:40])
db.close()
