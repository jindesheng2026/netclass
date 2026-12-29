# -*- coding: utf-8 -*-
"""D36 C档留档: 8条存疑挂 issue_r02 sev2 待回源。
HOLD_CLEAR: 学生版/原卷版本无答案, 点拨误抽 -> answer清空 ha=0。
HOLD_SRC: 解析版 .doc 本机不可读, 答案待回源, 现状保留挂标。
"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

HOLD_CLEAR={
 394688:'rid40919 学生版(同rid40920教师版三数比大小); 源卷无答案, "我的好方法"点拨误抽入答案; 清空点拨置空, 待教师版入库补答案, 不跨卷复制',
 226589:'rid20228 原卷版(同rid20229解析版生物免疫题); 源卷无答案, "考点定位"串入; 清空置空, 待解析版回补',
}
HOLD_SRC={
 144464:'rid20229 解析版生物免疫题(抗体-抗原图); .doc二进制本机无Office/WPS不可读, 答案(免疫类型/抗原)待回源解析版核对; 考点定位串入待剥离',
 152938:'rid43072 解析版骑车省时间应用题; 题图家-博物馆12.6km/博物馆-游乐园17.4km/直达25km, 推算省1/3小时; stem无详解段, 待回源解析版核对答案值',
 153600:'rid44672 解析版出油率填空(17%, 0.51吨); 推算大豆3吨, stem无详解段, 待回源核对; 易错提示串入待剥离',
 1571168:'rid51843 解析版循环小数移动圆点; 答案为循环节上标公式图025.png, 多位循环节文本不可靠; 待回源解析版核对',
 1571427:'rid51702 同题多卷(循环小数移动圆点); 答案图025, 待回源核对; 易错提示串入',
 1571468:'rid52087 同题多卷(循环小数移动圆点); 答案图025, 待回源核对; 易错提示串入',
}
ALL={**HOLD_CLEAR,**HOLD_SRC}

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,note in ALL.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print('缺失',qid); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'护栏',g,a,m,'->',('跳过' if guard else ('CLEAR' if qid in HOLD_CLEAR else 'SRC')))
    print('  ans:',repr(q['answer'][:60]))
    if not guard: rows.append((q,note,qid in HOLD_CLEAR))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd36hold_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,note,clear in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D36-HOLD-R02',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D36-HOLD-R02','HOLD',note,'d36',ts))
    w.execute("DELETE FROM quality_flags WHERE qid=? AND flag='issue_r02'",(qid,))
    w.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) VALUES(?,?,?,?,?,?,?,?)""",
        (qid,rid,'issue_r02',2,note,ts,'d36',1))
    w.execute("DELETE FROM q_issue_tags WHERE qid=? AND tag='answer_hold'",(qid,))
    w.execute("""INSERT INTO q_issue_tags(qid,rid,tag,note,uid,at) VALUES(?,?,?,?,?,?)""",
        (qid,rid,'answer_hold',note,'d36',ts))
    if clear:
        w.execute("UPDATE questions SET answer='',has_answer=0 WHERE id=?",(qid,))
        w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
            answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('留档',qid,'清空' if clear else '待回源')
w.commit(); w.close(); print('备份',bk)
