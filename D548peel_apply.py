# -*- coding: utf-8 -*-
"""D548 C档中段分析段粘stem: 题面完整闭合, 分析段前置并入analysis。dry-run 默认, --apply 落盘。"""
import os,sys,sqlite3,re,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
TAGS=['【答案】','【分析】','【解析】','【详解】','【点睛】','【考点】','【专题】']
# ANA 与题干同主题白名单; 剔除: 2268311/2273017 多段混杂留档; 2281671/2283832/2283848 ANA错挂他题转错挂核查
ALLOW={2265081,2265088,2266003,2266004,2266021,2266024,2266026,2269875,2269905,
       2272296,2272319,2272340,2272363,2281466,2281496,2281518,2281694,2281740,2281911}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
plan=[]
for r in rows:
    st=r['stem'] or ''
    if not st: continue
    pos=[(st.find(t),t) for t in TAGS if st.find(t)>=0]
    if not pos: continue
    i,tag=min(pos)
    if not (0.34<=i/len(st)<=0.55 and (r['analysis'] or '').strip()): continue
    front=st[:i].rstrip()
    tail=st[i:]
    ans_m=re.match(r'【答案】[^\n【]*\n?',tail)
    seg=tail[ans_m.end():] if ans_m else tail
    if not seg.strip(): continue
    if r['id'] not in ALLOW: continue
    # 题面护栏: 截后须 ≥6 字且含 ≥4 汉字
    if len(front)<6 or len(re.findall(r'[一-鿿]',front))<4: continue
    plan.append((r,front,seg.strip()))
print('候选:',len(plan))
ids=[r['id'] for r,_,_ in plan]
ph=','.join('?'*len(ids))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
guard=[q for q in ids if q in g or q in an or q in mb or q in EX]
print('护栏命中:',guard)
if guard: sys.exit('护栏跳过')
before={'total':db.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
        'pool':db.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('基线',before); db.close()
if not APPLY: print('\n[dry-run]'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd548_peel_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
rids=set()
for r,front,seg in plan:
    qid=r['id']; rid=r['resource_id']; rids.add(rid)
    old_ana=(r['analysis'] or '').strip()
    new_ana=(seg+'\n'+old_ana) if old_ana else seg
    json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D548-PEEL',r['qtype'],r['has_answer'],r['stem'],r['options'],r['answer'],r['analysis'],r['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D548-PEEL','FIX','C档中段【分析/解析/考点】段粘stem, 题面完整闭合, 分析段前置并入analysis; answer/images不动','d548',ts))
    w.execute('UPDATE questions SET stem=?,analysis=? WHERE id=?',(front,new_ana,qid))
    print('已归位',qid)
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('完成 归位%d 备份%s 基线后%s'%(len(plan),bk,after)); w.close()
