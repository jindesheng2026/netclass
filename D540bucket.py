# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 引导标签（按出现顺序，最早定位）
LEAD=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】','【考点】','【点评】','【名师点睛】']
rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
buckets={'A_tail_anaempty':0,'B_head':0,'C_anaok':0,'D_ansempty':0,'none':0}
detail={'A':[],'D':[]}
for r in rows:
    stem=r['stem'] or ''
    if not any(t in stem for t in LEAD): continue
    # 最早引导词位置
    pos=[(stem.find(t),t) for t in LEAD if stem.find(t)>=0]
    pos.sort(); i,tag=pos[0]
    pre=stem[:i].strip()
    ana=(r['analysis'] or '').strip()
    ans=(r['answer'] or '').strip()
    if len(pre)<=12:
        buckets['B_head']+=1; continue
    if len(pre)<6:
        buckets['B_head']+=1; continue
    if not ana:
        if not ans:
            buckets['D_ansempty']+=1
            if len(detail['D'])<15: detail['D'].append((r['id'],r['rid'],tag,i,len(stem)))
        else:
            buckets['A_tail_anaempty']+=1
            if len(detail['A'])<15: detail['A'].append((r['id'],r['rid'],tag,i,len(stem)))
    else:
        buckets['C_anaok']+=1
print('在池含引导标签分档:',buckets)
print('--- A档(ans有值,ana空)样本 ---')
for x in detail['A']: print(x)
print('--- D档(ans空,ana空)样本 ---')
for x in detail['D']: print(x)
db.close()
