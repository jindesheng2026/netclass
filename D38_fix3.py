# -*- coding: utf-8 -*-
"""D38 第二批定点回源修复:
1868851 题干分式(2x-5)/2 丢失回补 + 剥纯白破图占位 p36_4
2092222 方程组两行粘连回源还原 + 答案去尾部 x<3/2 分式残片
dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row

def guard(qid):
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    return g+a+m>0 or qid in EX

plan=[]
# ---- 1868851 ----
q=con.execute('select * from questions where id=1868851').fetchone()
if guard(q['id']):
    print('!! 护栏跳过',q['id'])
else:
    stem_new='（23-24 六年级下·上海松江·期末）不等式 (2x-5)/2 ≤ 0 的非负整数解是 ．'
    ana=q['analysis'] or ''
    ana_new=ana.replace('【IMG:p732487_p36_4.png】','').replace('，  \n','，\n').strip()
    imgs=json.loads(q['images'] or '[]')
    imgs_new=[x for x in imgs if x!='p732487_p36_4.png']
    plan.append(dict(q=q,code='D38-FIX-FRAC',action='FIX',
        detail='题干分式(2x-5)/2回源回补;剥离纯白破图占位p36_4(762B)',
        stem_new=stem_new,ana_new=ana_new,imgs_new=imgs_new,ans_new=q['answer']))

# ---- 2092222 ----
q=con.execute('select * from questions where id=2092222').fetchone()
if guard(q['id']):
    print('!! 护栏跳过',q['id'])
else:
    stem_new='若关于x 的不等式组 {3-2x>0, x≥m} 有且只有2 个整数解，则m 的取值范围是 __________．'
    ans_new='-1<m≤0'
    plan.append(dict(q=q,code='D38-FIX-SYS',action='FIX',
        detail='方程组两行粘连回源还原(3-2x>0;x≥m);答案去尾部x<3/2分式残片"3 3"',
        stem_new=stem_new,ana_new=q['analysis'],imgs_new=json.loads(q['images'] or '[]'),ans_new=ans_new))

for p in plan:
    q=p['q']
    print('='*50,q['id'],'rid',q['resource_id'],q['qtype'],p['code'])
    print('OLD stem:',repr(q['stem']))
    print('NEW stem:',repr(p['stem_new']))
    print('OLD ans :',repr(q['answer']))
    print('NEW ans :',repr(p['ans_new']))
    print('OLD img :',q['images'])
    print('NEW img :',json.dumps(p['imgs_new'],ensure_ascii=False))
    if p['ana_new']!=q['analysis']:
        print('OLD ana :',repr(q['analysis'][:160]))
        print('NEW ana :',repr(p['ana_new'][:160]))
con.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd38fix2_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for p in plan:
    q=p['q']; qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,p['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,p['code'],p['action'],p['detail'],'d38',ts))
    w.execute('UPDATE questions SET stem=?,answer=?,analysis=?,images=? WHERE id=?',
        (p['stem_new'],p['ans_new'],p['ana_new'],json.dumps(p['imgs_new'],ensure_ascii=False),qid))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit()
print('备份',bk)
w.close()
