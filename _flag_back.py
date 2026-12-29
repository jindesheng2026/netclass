# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
BACK=['fig_orphan','stem_long','shared_fig']
KEEP_OUT=['formula_lost_hint','missing_script','analysis_mixed','formula_lost','stem_tail_open','issue_r01','issue_r02','issue_r04','issue_r12_dup','issue_r15_ans','issue_r15_multians','relic_stem','empty_stem','fffd','ans_paper','dup_in_bank','opt_bad','answer_missing','ans_is_stem','d264_reparse','answer_filled_d264','answer_rejected_d264','ans_refirmed','stem_tail_title','issue_r01_frag','issue_r06_block','issue_r06_suspect','issue_r07_block','issue_r09_stem_onlyopt','mix_opt','formula_img_pile','ans_empty_bracket','footer','same_src','img_missing']
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    bk=set(r[0] for r in c.execute("select qf.qid from quality_flags qf join questions q on q.id=qf.qid where qf.flag in (%s) and qf.active=1 and q.txt_bad='质检标记批量出池'"%','.join("'%s'"%f for f in BACK)).fetchall())
    ko=set(r[0] for r in c.execute("select qf.qid from quality_flags qf where qf.flag in (%s) and qf.active=1"%','.join("'%s'"%f for f in KEEP_OUT)).fetchall())
    ids=sorted(bk-ko)
    print('拟回购',len(ids),'因仍挂其他出池族而排除',len(bk&ko))
    bak={r[0]:(r[1],r[2]) for r in c.execute('select id,txt_bad,txt_reason from _flag_out_bak').fetchall()} if False else None
    # 从备份取原值
    orig={}
    for i in range(0,len(ids),400):
        ch=ids[i:i+400]
        for r in c.execute('select id,txt_bad,txt_reason from _flag_out_bak where id in (%s)'%','.join(str(x) for x in ch)).fetchall():
            orig[r[0]]=(r[1],r[2])
    n=0
    for i in range(0,len(ids),400):
        ch=ids[i:i+400]
        for qid in ch:
            tb,tr=orig.get(qid,(0,0))
            c.execute('update questions set pickable=1, txt_bad=?, txt_reason=? where id=? and pickable=0',[tb,tr,qid]); n+=1
    c.commit()
    print('已回购',n,'池内',c.execute('select sum(pickable) from questions').fetchone()[0])
