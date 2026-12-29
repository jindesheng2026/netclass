import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
r=db.q1("select txt_bad,txt_reason,opts_bad,cond_bad,cond_reason,pickable,has_answer,is_final,src_seq,diff_score from questions where id=2100421")
print(r)
