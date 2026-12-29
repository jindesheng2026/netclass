# -*- coding: utf-8 -*-
"""图占位扩展名归一：题干写 【IMG:x.wmf】，实际抽出来的是 x.png。

Word/WPS 里的 WMF/EMF 公式图，抽图时统一转成了 PNG，但占位名还留着 .wmf，
渲染时按 .wmf 找不到文件 → 整张图空白。2026-12-04 化学验收图上大面积踩到。

只改 stem/options 里的占位文本，不动 images 列表。

用法：
  python tools/fix_img_ext.py dry [条数] [--subject 化学]
  python tools/fix_img_ext.py run [--subject 化学]
"""
import sqlite3, re, json, os, sys, csv, datetime

DB = r"E:\jin\netclass\data\app.db"
REF = re.compile(r"【(?:IMG|FIG):([^】]+)】")
subj = None
if "--subject" in sys.argv:
    subj = sys.argv[sys.argv.index("--subject") + 1]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "dry"
    lim = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 10
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    sql = """select q.id,q.stem,q.options,q.images from questions q join resources r on r.id=q.resource_id
             where q.images!='' """
    args = []
    if subj:
        sql += " and r.subject=?"; args.append(subj)
    rows = c.execute(sql, args).fetchall()
    todo = []
    for r in rows:
        try:
            imgs = json.loads(r["images"] or "[]")
        except Exception:
            continue
        have = {os.path.splitext(x)[0]: x for x in imgs}
        newstem, n1 = REF.subn(lambda m: "【IMG:%s】" % have.get(os.path.splitext(m.group(1))[0], m.group(1))
                               if os.path.splitext(m.group(1))[0] in have and have[os.path.splitext(m.group(1))[0]] != m.group(1)
                               else m.group(0), r["stem"] or "")
        newopt, n2 = REF.subn(lambda m: "【IMG:%s】" % have.get(os.path.splitext(m.group(1))[0], m.group(1))
                              if os.path.splitext(m.group(1))[0] in have and have[os.path.splitext(m.group(1))[0]] != m.group(1)
                              else m.group(0), r["options"] or "")
        if (r["stem"] or "") != newstem or (r["options"] or "") != newopt:
            todo.append((r["id"], r["stem"], newstem, r["options"], newopt))
    print("扫 %d 题，需改 %d 题（subject=%s）" % (len(rows), len(todo), subj or "全库"))
    for qid, s0, s1, o0, o1 in todo[:lim]:
        old = (s0 or o0)[:120].replace("\n", " ")
        new = (s1 or o1)[:120].replace("\n", " ")
        print("  #%s\n    旧 %s\n    新 %s" % (qid, old, new))
    if mode != "run":
        print("\n[dry] 加 run 写入"); return
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log = []
    for qid, s0, s1, o0, o1 in todo:
        c.execute("update questions set stem=?, options=? where id=?", (s1, o1, qid))
        log.append([qid, "图占位扩展名归一", (s0 or o0 or "")[:200], (s1 or o1 or "")[:200], 1, ts])
    c.commit()
    with open(r"E:\jin\netclass\data\export\题库体检_修复留档.csv", "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(log)
    print("已写 %d 题" % len(todo))


if __name__ == "__main__":
    main()
