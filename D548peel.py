# -*- coding: utf-8 -*-
"""D548 C档中段分析段粘stem: 题面完整闭合, 分析段并入analysis。dry-run 默认, --apply 落盘。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
TAGS=['【答案】','【分析】','【解析】','【详解】','【点睛】','【考点】']
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
plan=[]
for r in rows:
    st=r['stem'] or ''
    if not st: continue
    # 首个引导标签位置
    pos=[(st.find(t),t) for t in TAGS if st.find(t)>=0]
    if not pos: continue
    i,tag=min(pos)
    if not (0.34<=i/len(st)<=0.55 and (r['analysis'] or '').strip()): continue
    front=st[:i].rstrip()
    tail=st[i:]
    # tail 中【答案】段(到下一标签前): answer 空则丢弃
    # 切出分析/解析段(去掉【答案】残片)
    ans_m=re.match(r'【答案】[^\n【]*\n?',tail)
    seg=tail[ans_m.end():] if ans_m else tail
    if not seg.strip(): continue
    # 护栏
    plan.append((r,front,seg))
print('候选:',len(plan))
for r,front,seg in plan:
    print('='*60,'#%d rid%s [%s] ans=%r'%(r['id'],r['resource_id'],r['qtype'],r['answer']))
    print(' NEW stem尾:',repr(front[-50:]))
    print(' NEW ana头:',repr(seg[:70]))
if not APPLY:
    print('\n[dry-run]'); db.close(); sys.exit(0)
# 护栏
ids=[r['id'] for r,_,_ in plan]
ph=','.join('?'*len(ids))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
guard=[q for q in ids if q in g or q in an or q in mb or q in EX]
print('护栏命中:',guard); db.close()
if guard: sys.exit('护栏跳过')
