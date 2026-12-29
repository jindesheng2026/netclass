# -*- coding: utf-8 -*-
"""D38 定点回源修复: 1648094 题干指数上标还原(源docx superscript + analysis上标佐证)。"""
import os, sys, sqlite3, json, datetime, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
d=con.execute('select * from questions where id=1648094').fetchone()
stem=d['stem']
sup=str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')
def to_sup(m): return m.group(1)+m.group(2).translate(sup)
# |a﹣b|2021 / |c﹣a|2020 : 紧随 |…| 后的纯数字串转上标
stem_new=re.sub(r'(\|[^|]+\|)(2021|2020)',to_sup,stem)
print('OLD:',repr(stem))
print('NEW:',repr(stem_new))
print('析 :',repr(d['analysis'][:60]))
con.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd38fix_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
qid=d['id']; rid=d['resource_id']
json.dump({k:d[k] for k in d.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute('UPDATE questions SET stem=? WHERE id=?',(stem_new,qid))
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,'D38-FIX-EXP',d['qtype'],d['has_answer'],d['stem'],d['options'],d['answer'],d['analysis'],d['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (qid,rid,'D38-FIX-EXP','FIX','题干指数2021/2020回源superscript还原为Unicode上标(源docx+analysis佐证)','d38',ts))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
print('已落盘 备份',bk)
w.close()
