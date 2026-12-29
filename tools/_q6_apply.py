# -*- coding: utf-8 -*-
"""D239 放量：截断「解析混入后续题」。--dry 先看，落盘需备份。"""
import os, sys, re, json, sqlite3, csv, datetime
os.chdir(r"E:\jin\netclass")
DRY = "--dry" in sys.argv
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
plan = json.load(open(r"data/_q6_plan_ok2.json", encoding="utf-8"))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
subj = {r["id"]: (r["subject"] or "", r["name"] or "") for r in c.execute("SELECT id, subject, name FROM resources")}

TIP = re.compile(r"题型\s*[一二三四五六七八九十]+")
LEFT_TAIL = ("压轴", "专题", "考点")

rows, skipped, rehits = [], [], 0
for p in plan:
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (p["id"],)).fetchone()["analysis"] or ""
    q = p["cut"]
    # D242 删过考点句会让长度变化，用 cut±200 内的题型标题重定位
    lo, hi = max(0, q - 200), min(len(a), q + 200)
    cand = [m.start() for m in TIP.finditer(a, lo, hi)]
    if cand:
        q = min(cand, key=lambda x: abs(x - p["cut"]))
        if q != p["cut"]:
            rehits += 1
    # 切点左移吸收「压轴/专题/考点」孤立词
    head = a[max(0, q - 8):q]
    shifted = False
    for t in LEFT_TAIL:
        m = re.search(t + r"\s*$", head)
        if m:
            q = max(0, q - 8) + m.start()
            shifted = True
            break
    # 左移后若停在左括号（如「【考点题型二」），把括号一起吸收
    while q > 0 and a[q - 1] in "【[（(《【":
        q -= 1
        shifted = True
    if len(a) - q < 100:
        skipped.append({"qid": p["id"], "why": "切后不足100字", "len": len(a), "cut": q}); continue
    if q <= 0:
        skipped.append({"qid": p["id"], "why": "切点归零", "len": len(a)}); continue
    new = a[:q].strip()          # 保留本题解析（切点之前），删掉混入的后段
    if len(new) < 100:
        skipped.append({"qid": p["id"], "why": "strip后不足100字"}); continue
    if len(a) - q < 100:
        skipped.append({"qid": p["id"], "why": "切除部分不足100字"}); continue
    rows.append({"qid": p["id"], "rid": p["rid"], "seq": p["seq"],
                 "卷名": subj.get(p["rid"], ("", ""))[1][:40], "学科": subj.get(p["rid"], ("", ""))[0],
                 "旧字数": len(a), "新字数": len(new), "切点": q,
                 "移位": "重定位" if q != p["cut"] else "", "左移": "是" if shifted else "",
                 "尾巴": a[max(0, q - 70):q].replace("\n", " ⏎ "),
                 "切头": new[:110].replace("\n", " ⏎ "),
                 "old": a, "new": new})

print("可切 %d 题，跳过 %d 题，其中重定位 %d 题" % (len(rows), len(skipped), rehits))
print("学科分布:", {k: sum(1 for r in rows if r["学科"] == k) for k in {r["学科"] for r in rows}})
print("跳过原因:", {k: sum(1 for s in skipped if s["why"] == k) for k in {s["why"] for s in skipped}})

if not DRY:
    bkp = os.path.join(r"data\backup", "解析混入后续题_截断_%s.json" % STAMP)
    with open(bkp, "w", encoding="utf-8") as f:
        json.dump([{k: r[k] for k in ("qid", "rid", "seq", "old", "new", "切点")} for r in rows], f, ensure_ascii=False)
    for r in rows:
        c.execute("UPDATE questions SET analysis=? WHERE id=?", (r["new"], r["qid"]))
    c.commit()
    print("已写库，备份:", bkp)

outp = os.path.join(r"data\export", "解析混入后续题_截断%s_%s.csv" % ("_dry" if DRY else "", STAMP))
with open(outp, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["qid", "rid", "seq", "卷名", "学科", "旧字数", "新字数", "切点", "移位", "左移", "尾巴", "切头"])
    w.writeheader(); w.writerows([{k: v for k, v in r.items() if k not in ("old", "new")} for r in rows])
print("清单:", outp)
c.close()
