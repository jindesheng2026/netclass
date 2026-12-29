# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 刚剥离的 rid 范围抽样：日志 d540 PEEL
logs=db.execute("SELECT qid,rid FROM q_review_log WHERE uid='d540' AND code='D540-PEEL' ORDER BY qid").fetchall()
print('PEEL 日志条数',len(logs))
LEAD=['【答案】','【分析】','【详解】','【思路点拨】','【解题过程】']
bad=0; ana_empty=0
for l in logs:
    r=db.execute('SELECT stem,analysis,answer FROM questions WHERE id=?',(l['qid'],)).fetchone()
    if not r: print('丢题',l['qid']); bad+=1; continue
    if any(t in (r['stem'] or '') for t in LEAD): bad+=1
    if not (r['analysis'] or '').strip(): ana_empty+=1
print('stem残留标签',bad,'ana空',ana_empty)
for l in logs[:5]:
    r=db.execute('SELECT stem,analysis,answer FROM questions WHERE id=?',(l['qid'],)).fetchone()
    print('---',l['qid'],'ANS=',repr(r['answer']))
    print('  STEM:',repr((r['stem'] or '')[:70]))
    print('  ANA :',repr((r['analysis'] or '')[:70]))
db.close()
