# -*- coding: utf-8 -*-
"""卷 47649 补 5 条漏抓答案（原文有『故答案为』，库里 answer 为空）"""
import os, io, json, sqlite3, time
os.chdir(r"E:\jin\netclass")
RID = 47649
ADD = {
    16: "解：画一个105°的角，除了用量角器画，我们还可以用三角尺上的 45°和 60°的角来画；故答案为：45，60．",
    25: "解：2.5×0.4÷2.5×0.4＝1÷2.5×0.4＝0.4×0.4＝0.16；0.16＜1，原题计算错误．故答案为：×．",
    26: "解：29□000≈30万，□里可以填：5、6、7、8、9；4.0□9≈4.0，□里可以填：0、1、2、3、4；"
        "6□6329 0000≈70亿，□里可以填9．故答案为：5、6、7、8、9；0、1、2、3、4；9．",
    29: "解：（1）α+125+75＝α+（125+75）；（2）25×7×2＝25×2×7；（3）（100+2）×25＝100×25+2×25；"
        "（4）79×101＝79×（100+1）．故答案为：125，75，25，5，100，2，25，100，1．",
    35: "解：5×25×7＝125×7＝875（千克）；答：25只兔子一周吃掉875千克青草．",
}
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
old = []
for seq, ans in ADD.items():
    q = c.execute("SELECT id, seq, answer FROM questions WHERE resource_id=? AND seq=?", (RID, seq)).fetchone()
    if not q:
        print("!! 无 seq", seq); continue
    if (q["answer"] or "").strip():
        print("!! seq=%s 已有答案，跳过（%s）" % (seq, q["answer"][:30])); continue
    old.append({"id": q["id"], "seq": seq, "answer": ""})
    c.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?", (ans, q["id"]))
c.commit()
p = r"data/backup/卷47649_补答案_%s.json" % time.strftime("%Y%m%d_%H%M%S")
json.dump(old, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("补 %d 条 -> %s" % (len(old), p))
for q in c.execute("SELECT seq, qtype, COALESCE(answer,'') a, has_answer, pickable FROM questions WHERE resource_id=? ORDER BY seq", (RID,)):
    print("seq=%-2s %-6s 答:%s… has_answer=%s pickable=%s" % (q["seq"], q["qtype"], q["a"][:26], q["has_answer"], q["pickable"]))
