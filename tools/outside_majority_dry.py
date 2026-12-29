# -*- coding: utf-8 -*-
"""大盘池外复判分档 dry（单进程）。
保留 KEEP：has_answer=1 且 analysis 非空 且 无 sev1 block。
删除 DEL：其余——双缺 / 缺答案有解析 / 缺解析有答案 / 命中 block。
BLOCK 剔除 stem_next_q（多小问综合题误报，护栏口径）。不写库。"""
import sqlite3, csv, os, re, sys, glob, collections, datetime, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db"); EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

BLOCK = {"empty_stem","relic_stem","ans_is_stem","fffd","mix_opt","opt_bad","img_missing",
         "bare_stem","stem_tail_title","anl_swallow","ans_leak","stem_has_ans","stem_garbled"}
# 豁免：嵌答案可剥回 / 题干完整仅答案填图号占位，前序已剔出删除集留档
EXEMPT = {"1203066", "1202862", "1048129"}

def flat(s): return re.sub(r"[\s　]", "", s or "")

cur = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
    coalesce(has_answer,0) FROM questions WHERE pickable=0""")
del_rows, keep_rows = [], []
reason = collections.Counter()
n = 0
while True:
    batch = cur.fetchmany(5000)
    if not batch: break
    for id, rid, seq, qt, st, op, an, al, img, ha in batch:
        n += 1
        st, op, an, al, img = st or "", op or "", an or "", al or "", img or ""
        qd = {"id": id, "resource_id": rid, "seq": seq, "qtype": qt, "stem": st,
              "options": op, "answer": an, "analysis": al, "images": img,
              "has_answer": ha, "pickable": 0, "_subject": smap.get(rid, "")}
        try:
            flags = qa.check_q(qd)
        except Exception:
            flags = []
        blocks = [f for f, sev, _ in flags if f in BLOCK]
        noans = not (an or "").strip(); noanl = not (al or "").strip()
        if str(id) in EXEMPT:
            keep_rows.append((id, rid, qt, ha, "豁免留档", "", st, op, an, al, img)); reason["豁免留档"] += 1
        elif blocks:
            r = "block:" + "/".join(sorted(set(blocks)))
            del_rows.append((id, rid, qt, ha, r, "|".join(f for f,_,_ in flags),
                             st, op, an, al, img)); reason["block"] += 1
        elif noans and noanl:
            del_rows.append((id, rid, qt, ha, "缺答案缺解析", "", st, op, an, al, img)); reason["双缺"] += 1
        elif noans:
            del_rows.append((id, rid, qt, ha, "缺答案有解析", "", st, op, an, al, img)); reason["缺答案有解析"] += 1
        elif noanl:
            del_rows.append((id, rid, qt, ha, "缺解析有答案", "", st, op, an, al, img)); reason["缺解析有答案"] += 1
        else:
            keep_rows.append((id, rid, qt, ha, "完整", "", st, op, an, al, img)); reason["完整保留"] += 1
    if n % 50000 == 0: print("  已扫", n, flush=True)

print("池外总计", n, " 删除集", len(del_rows), " 保留集", len(keep_rows))
print("分层", dict(reason))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
def dump(name, items):
    out = os.path.join(EXP, f"outside_majority_{name}_{stamp}.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid","rid","qtype","has_answer","kind","flags","stem","options","answer","analysis","images"])
        for id, rid, qt, ha, r, fl, st, op, an, al, img in items:
            w.writerow([id, rid, qt, ha, r, fl, st[:200], op[:200], an[:80], al[:120], img])
    print(name, out, len(items))
dump("del", del_rows); dump("keep", keep_rows)
con.close()
