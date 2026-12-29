# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, glob, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
bk=sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d28_*')))[-1]
js=glob.glob(os.path.join(bk,'*.json'))
print('备份目录',os.path.basename(bk),'JSON',len(js))
print('留痕 D28-FIX',db.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D28-FIX'").fetchone()[0])
print('基线 total',db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
      'pool',db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
      'golden',db.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
      'answers',db.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0],
      'manual',db.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0])

# 复核：留痕题修复后段内含分号解块，且无残留粘连 pure 段
BRK=re.compile(r'[（(]([^（）()]{2,80})[)）]')
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
VAR=r'[xyzkabcrmn tlpuvw]'
UNIT=re.compile(VAR+r'\s*=\s*[−–﹣-]?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?')
def split_B(seg):
    u=[(m.start(),m.end()) for m in UNIT.finditer(seg)]
    if len(u)<2: return False
    return u[0][0]==0 and u[-1][1]==len(seg) and all(b[0]==a[1] for a,b in zip(u,u[1:]))

logs=db.execute("SELECT qid,rid,detail FROM q_review_log WHERE code='D28-FIX'").fetchall()
print('留痕题',len(logs))
bad=0; nofix=0
for lg in logs:
    r=db.execute("SELECT stem,analysis,answer,pickable FROM questions WHERE id=?",(lg['qid'],)).fetchone()
    if not r: bad+=1; continue
    if r['pickable']!=1: bad+=1
    for fld in ('stem','analysis','answer'):
        for seg in BRK.findall(r[fld] or ''):
            if glue.search(seg) and split_B(seg) and '；' not in seg:
                nofix+=1; print(' 残留未修',lg['qid'],fld,seg)
print('丢失/护栏题异常',bad,'残留纯解块未修',nofix)
# 抽样展示
for lg in logs[:5]:
    r=db.execute("SELECT analysis,answer FROM questions WHERE id=?",(lg['qid'],)).fetchone()
    print(f"#{lg['qid']} detail={lg['detail']}")
db.close()
