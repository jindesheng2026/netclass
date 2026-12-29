# -*- coding: utf-8 -*-
import os,sqlite3,sys,datetime,json,gc
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
qid=144464; rid=20229
note=('rid20229 解析版生物免疫题(抗体-抗原图 p20229_041.png); 经LibreOffice headless转txt复核, 源卷【答案】留空, 文本层仅考点定位点拨, '
      '免疫类型(特异性/非特异性)与抗原答案在原图; 无源卷答案佐证不反推, 维持issue_r02 sev2留档, 待教师版/图解答案链路')
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
con.close(); gc.collect()
if not APPLY:
    print('dry-run 备注:',note); sys.exit(0)
bk=os.path.join(config.DATA_DIR,'backup',f'd36holdnote_{ts}'); os.makedirs(bk,exist_ok=True)
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("UPDATE quality_flags SET detail=?, source='d36' WHERE qid=? AND flag='issue_r02'",(note,qid))
w.execute("UPDATE q_issue_tags SET note=? WHERE qid=? AND tag='answer_hold'",(note,qid))
w.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
  (qid,rid,'D36-HOLD-R02','HOLD','LibreOffice转txt复核源卷答案空, 无源卷佐证不反推, 维持留档','d36',ts))
w.commit(); w.close(); print('已更新留档备注',qid,'备份',bk)
