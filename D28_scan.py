# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
print('护栏 golden',len(gold),'answers',len(ans),'manual',len(mb))

par=re.compile(r'[（(]([^（）()]{2,80})[)）]')
# 粘连点：=右端 直接接 新方程变量=（右端尾数字/变量，中间无分隔符）
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
# 分隔符：方程间合法分隔
sep=re.compile(r'[；;，,、①②③④⑤⑥⑦⑧⑨\n]')
# 连等式（分式比）
ratio=re.compile(r'/')
CTX=re.compile(r'方程组|满足|方程|解是|解得|好解|非负整数')

rows=[]
guard=0
for q in db.execute("SELECT id,resource_id,qtype,stem,analysis,answer,pickable FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb:
        guard+=1; continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    segs=par.findall(blob)
    bad=[]
    for seg in segs:
        if seg.count('=')>=2 and glue.search(seg) and not sep.search(seg):
            # 排除连等式：段内全为分式比
            if ratio.search(seg) and re.fullmatch(r'[^=]*\/[^=]*(=[^=]*\/[^=]*)+',seg):
                continue
            bad.append(seg)
    if bad:
        rows.append((q['id'],q['resource_id'],q['qtype'],q['pickable'],CTX.search(blob) is not None,bad))

print('\n护栏剔出',guard)
print('精扫粘连候选题',len(rows))
print('在池 pick=1:',sum(1 for r in rows if r[3]==1))
print('含方程组语境:',sum(1 for r in rows if r[4]))
rc=Counter(r[1] for r in rows)
print('涉及卷',len(rc),'top:',rc.most_common(12))
print('\n--- 样本（在池） ---')
n=0
for r in rows:
    if r[3]==1:
        print(f"#{r[0]} rid{r[1]} {r[2]} ctx={r[4]}")
        for b in r[5][:2]: print('   (',b,')')
        n+=1
        if n>=30: break
db.close()
