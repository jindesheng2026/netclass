# -*- coding: utf-8 -*-
"""44 题：按 x 排序把 4 张选项图从题干搬进 A/B/C/D
dry 默认，--apply 落库（备份 _q44_bak）
"""
import sys, os, json, re, csv
sys.path.insert(0, r"E:\jin\netclass")
import db

OUT = r"E:\jin\netclass\data\export"
ORDER = json.load(open(os.path.join(OUT, "_q44_order.json"), encoding="utf-8"))
APPLY = "--apply" in sys.argv
XRE = re.compile(r"【IMG:([^】]+)】")

# 只处理匹配成功且需重排的
plan = [x for x in ORDER if x["ok"] and x["order"] != [0, 1, 2, 3]]
print("待重排:", len(plan))


def build(stem, imgs, order):
    """把 imgs 按 order 排成 A/B/C/D，从 stem 里删掉 4 个 IMG 和尾部 A．B．C．D"""
    new_imgs = [imgs[i] for i in order]
    s = stem
    for fn in imgs:
        s = s.replace("【IMG:%s】" % fn, "")
    # 清尾部空标签行
    s = re.sub(r"\n\s*A．\s*B．\s*C．\s*D．\s*$", "", s)
    s = re.sub(r"\s*A．\s*B．\s*C．\s*D．\s*$", "", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"\n{2,}", "\n", s).strip()
    opts = ["【IMG:%s】" % fn for fn in new_imgs]
    return s, opts


with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    if APPLY:
        c.execute("create table if not exists _q44_bak as select * from questions where 0")
    results = []
    for p in plan:
        qid = p["qid"]
        row = c.execute("select stem, options, images, answer from questions where id=?", (qid,)).fetchone()
        if not row:
            results.append((qid, "题不存在", "", "")); continue
        stem, options, images, answer = tuple(row)
        new_stem, new_opts = build(stem, p["imgs"], p["order"])
        # 图数校验：新 options 必须 4 个 IMG，且都在磁盘
        if len(new_opts) != 4:
            results.append((qid, "选项数≠4", "", "")); continue
        miss = [fn for fn in p["imgs"]
                if not os.path.exists(os.path.join(r"E:\jin\netclass\data\media", str(p["rid"]), fn))]
        if miss:
            results.append((qid, "磁盘缺图 %s" % miss, "", "")); continue
        if "【IMG:" in new_stem.split("【IMG:")[0] and False:
            pass
        # 题干里不应再有这 4 个 IMG
        left = [fn for fn in p["imgs"] if fn in new_stem]
        if left:
            results.append((qid, "题干仍有IMG %s" % left, "", "")); continue
        results.append((qid, "OK", new_stem, json.dumps(new_opts, ensure_ascii=False), answer))
        if APPLY:
            c.execute("insert into _q44_bak select * from questions where id=? and id not in (select id from _q44_bak)", (qid,))
            new_opts_str = json.dumps(new_opts, ensure_ascii=False)
            c.execute("update questions set stem=?, options=? where id=?", (new_stem, new_opts_str, qid))
    if APPLY:
        c.commit()

ok = [r for r in results if r[1] == "OK"]
no = [r for r in results if r[1] != "OK"]
print("\n处理成功:", len(ok), "   跳过:", len(no))
for r in no:
    print("  #%-8s %s" % (r[0], r[1]))

with open(os.path.join(OUT, "选项图堆题干_重排_20261214.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题号", "卷ID", "状态", "答案", "新选项", "新题干截尾"])
    for p in plan:
        rid = p["rid"]
        r = next((x for x in results if x[0] == p["qid"]), None)
        if not r: continue
        w.writerow([p["qid"], rid, r[1], r[4] if len(r) > 4 else "",
                    r[3] if len(r) > 3 else "", (r[2] or "")[-120:].replace("\n", " / ")])

print("\n" + ("已落库" if APPLY else "dry run（未落库）"))
for r in ok[:5]:
    print("=" * 60)
    print("#%s answer=%s" % (r[0], r[4]))
    print("新选项:", r[3])
    print("新题干尾:", (r[2] or "")[-100:].replace("\n", " / "))
