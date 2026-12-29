import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for qid in (1873350, 1877841, 1878241, 1881939, 1889637, 1927527, 1927775):
    q = c.execute("SELECT id, resource_id, seq, qtype, stem, answer, analysis, has_answer, pickable, txt_bad FROM questions WHERE id=?", (qid,)).fetchone()
    if not q: print(qid, "不存在"); continue
    print("qid=%s rid=%s seq=%s %s has_answer=%s pickable=%s txt_bad=%s" % (q["id"], q["resource_id"], q["seq"], q["qtype"], q["has_answer"], q["pickable"], q["txt_bad"]))
    print("   stem:", repr(q["stem"])[:220])
    print("   ans :", repr(q["answer"])[:160])
    print("   ana :", repr(q["analysis"])[:100])
