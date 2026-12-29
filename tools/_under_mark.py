# -*- coding: utf-8 -*-
"""欠切扫描判为「答案文件」的卷标非试卷：parse_status='notpaper'，清空题与计数。
名单：data/export/欠切_answerfile分型.json 的 A+B + C 中确认的答案文件/答题卡，
      排除 C 里经核为真试卷的 3 卷（13992 / 20004 / 20132，正文抽取失败整篇一行，但内容是试卷）。
用法: python tools/_under_mark.py            # dry
      python tools/_under_mark.py --write
"""
import os, sys, json, time, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
WRITE = "--write" in sys.argv
EXCL = {13992, 20004, 20132, 2286, 17634, 17744}

d = json.load(open(r"data\export\欠切_answerfile分型.json", encoding="utf-8"))
ids = [x["rid"] for x in d["A"]] + [x["rid"] for x in d["B"]]
ids += [x["rid"] for x in d["C"] if x["rid"] not in EXCL]
ids = sorted(set(ids))
print("标非试卷名单 %d 卷（排除真试卷 %s）" % (len(ids), sorted(EXCL)), "写库" if WRITE else "干跑")

conn = sqlite3.connect(r"data/app.db", timeout=60)
conn.execute("PRAGMA journal_mode=WAL")
conn.row_factory = sqlite3.Row
bak = []
nq_tot = 0
n_ans_tot = 0
for rid in ids:
    qs = [dict(x) for x in conn.execute("SELECT * FROM questions WHERE resource_id=?", (rid,))]
    rec = conn.execute("SELECT name,parse_status,question_count FROM resources WHERE id=?", (rid,)).fetchone()
    nq_tot += len(qs)
    n_ans_tot += sum(1 for q in qs if q.get("has_answer"))
    print("  %-7s %-50s 题 %d 答 %d | %s" % (rid, (rec["name"] or "")[:50], len(qs),
          sum(1 for q in qs if q.get("has_answer")), rec["parse_status"]))
    if WRITE:
        bak.append({"rid": rid, "name": rec["name"], "questions": qs})
        with conn:
            conn.execute("DELETE FROM question_fp WHERE qid IN (SELECT id FROM questions WHERE resource_id=?)", (rid,))
            conn.execute("DELETE FROM questions WHERE resource_id=?", (rid,))
            conn.execute("UPDATE resources SET parse_status='notpaper', question_count=0, answer_count=0,"
                         " parse_msg=? WHERE id=?",
                         ("欠切扫描判为纯答案文件（正文为参考答案/评分标准，题号-答案对密集）：标非试卷，不参与解析与抽题", rid))
print("合计残题 %d（带答案 %d）" % (nq_tot, n_ans_tot))
if WRITE:
    p = r"data\backup\欠切答案文件判非试卷_%s.json" % time.strftime("%Y%m%d_%H%M%S")
    json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    print("备份", p, len(bak), "卷")
    print("notpaper 现状:", conn.execute("SELECT COUNT(*) FROM resources WHERE parse_status='notpaper'").fetchone()[0])
