# -*- coding: utf-8 -*-
"""B 档二次收紧：读 outside_bucket 清单，逐条复算 check_q，剔掉误报。

收紧规则（仅作用于 DEL_TIGHT）：
  stem_next_q  sev=1（数理吞题）→ 删；sev=2（语英材料合并）→ 剔出删除
  stem_has_ans  sev=1（截断后题干<8字，坏）→ 删；sev=0 可截修 / sev=2 人工 → 剔
  stem_tail_open  images 空且 answer 空（悬空无图无答案）→ 删；否则剔
DEL_SAFE 不收紧，整批进删除集。
只读不写库；输出收紧后删除清单 + 剔除清单。
用法：python tools/outside_tighten.py
"""
import sqlite3, os, csv, sys, collections, datetime, glob, re
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa

DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

src = sorted(glob.glob(os.path.join(ROOT, "data", "export", "outside_bucket_*.csv")))[-1]
rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))

def load(qid):
    d = con.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,
        coalesce(has_answer,0) FROM questions WHERE id=?""", (qid,)).fetchone()
    if not d: return None
    q = {"id": d[0], "resource_id": d[1], "seq": d[2], "qtype": d[3], "stem": d[4] or "",
         "options": d[5] or "", "answer": d[6] or "", "analysis": d[7] or "",
         "images": d[8] or "", "has_answer": d[9], "_subject": smap.get(d[1], "")}
    return q

def norm(d):
    if isinstance(d, dict): d = d.get("detail", "")
    return "" if d is None else str(d)

# 二次细分标记：题干尾部串入答案清单/解析段（真坏）；起头即整段解析（真坏）
TAIL_PARSE = re.compile(r"故选|∴|∵|答案[:：]|思路分析|思路解析|名师详解|名师|详解|解析[:：]|1[\.、]A|2[\.、]B|3[\.、]C|4[\.、]D")
HEAD_PARSE = re.compile(r"^\s*(答案|解析|∵|∴|故选|【答案】|【解析】)")
EMBED_ANS = re.compile(r"[=＝＝]\s*[-−]?\d|[＝=]\s*[A-D]|是\s*[-−]?\d|为\s*[-−]?\d")

del_rows, keep_rows = [], []
tight_stat = collections.Counter()

for r in rows:
    if r["bucket"] == "DEL_SAFE":
        del_rows.append(r); continue
    if r["bucket"] != "DEL_TIGHT":
        continue
    q = load(r["qid"])
    if q is None:
        keep_rows.append({**r, "tight": "缺失剔"}); continue
    flags = qa.check_q(q)
    flag = r["flag"]
    sev = None
    for f, s, dtl in flags:
        if f == flag:
            sev = s; break
    st = q["stem"] or ""
    if flag == "stem_next_q":
        # 抽样核验：池外缺答案题上 next_q 判据大面积误触发（多为完整综合题，仅答案空），
        # 尾部标记也会命中"模型理解/探究"等词，误伤率未达阈值 → 整档不删，转待补答案/人工复核。
        keep_rows.append({**r, "tight": "next_q完整题缺答案→待补答案/人工复核"}); tight_stat["next_q整档剔"] += 1
    elif flag == "stem_has_ans":
        if HEAD_PARSE.search(st):
            del_rows.append(r); tight_stat["has_ans整段解析删"] += 1
        elif EMBED_ANS.search(st):
            keep_rows.append({**r, "tight": "has_ans嵌答案→剥回修"}); tight_stat["has_ans嵌答案剔"] += 1
        else:
            keep_rows.append({**r, "tight": "has_ans误报留"}); tight_stat["has_ans误报剔"] += 1
    elif flag == "stem_tail_open":
        no_img = q["images"] in ("", "[]")
        no_ans = not q["answer"].strip()
        if no_img and no_ans:
            del_rows.append(r); tight_stat["tail_open悬空删"] += 1
        else:
            keep_rows.append({**r, "tight": "tail_open有图/有答剔"}); tight_stat["tail_open剔"] += 1
    else:
        keep_rows.append({**r, "tight": "未规则剔"})

print("删除集", len(del_rows), " 剔出集", len(keep_rows))
print("收紧明细", dict(tight_stat))

# 删除集按原 flag 分布
del_flag = collections.Counter(r["flag"] for r in del_rows)
print("删除集 flag 分布", dict(del_flag))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
out_del = os.path.join(ROOT, "data", "export", f"outside_del_{stamp}.csv")
with open(out_del, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "sev", "detail", "stem"])
    for r in sorted(del_rows, key=lambda x: (x["flag"], int(x["qid"]))):
        w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], r["bucket"], r["flag"],
                    r["sev"], r["detail"], r.get("stem", "")])
out_keep = os.path.join(ROOT, "data", "export", f"outside_tightkeep_{stamp}.csv")
with open(out_keep, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "qtype", "has_answer", "bucket", "flag", "sev", "detail", "tight", "stem"])
    for r in sorted(keep_rows, key=lambda x: (x["tight"], int(x["qid"]))):
        w.writerow([r["qid"], r["rid"], r["qtype"], r["has_answer"], r["bucket"], r["flag"],
                    r["sev"], r["detail"], r["tight"], r.get("stem", "")])
print("删除清单", out_del, len(del_rows))
print("剔除清单", out_keep, len(keep_rows))
con.close()
