import sys
sys.path.insert(0, r"E:\jin\netclass")
import qa
q={"stem":"…用图象可以表示为（） 【IMG:p1.png】【IMG:p2.png】【IMG:p3.png】【IMG:p4.png】\nA． B． C． D．","options":"[]"}
print(qa.check_q(q))
q2={"stem":"正常题 【IMG:p1.png】","options":"[\"A\"]"}
print(qa.check_q(q2))
