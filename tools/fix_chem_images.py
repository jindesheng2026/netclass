# -*- coding: utf-8 -*-
"""化学题配图对齐：images 字段与题干/选项里的 【IMG:xxx】 占位对齐。

两类问题（2026-12-04 化学全量后统计）：
  A 有占位但 images 多出（4,262 题）——整卷图片被整段挂到单题，裁到被引用的那些
  B 无占位但有 images（1,893 题）——图片在库但题干没有占位，渲染时整题无图，
    把图按序追加到题干末尾，至少先让图可见

用法：
  python tools/fix_chem_images.py dry 12
  python tools/fix_chem_images.py run
"""
import sqlite3, re, json, sys, os, csv, datetime

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
REF = re.compile(r"【(?:IMG|FIG):([^】]+)】")
# 题干明确指代配图（如图/下图/图中/甲图/图1）才补占位，避免把整卷残留图贴上去
NEED = re.compile(r"[如见]图|图[中示甲乙丙丁A-D0-9]|下列?图|由图|图示|读图|图像|微观示意图")


def plan():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    rows = c.execute("""select q.id,q.resource_id,q.stem,q.options,q.images from questions q
        join resources r on r.id=q.resource_id where r.subject='化学'""").fetchall()
    A, B = [], []
    for r in rows:
        try:
            imgs = json.loads(r["images"] or "[]")
        except Exception:
            continue
        if not imgs:
            continue
        txt = (r["stem"] or "") + " " + (r["options"] or "")
        refs = REF.findall(txt)
        if not refs:
            opts = (r["options"] or "").strip()
            if NEED.search(r["stem"] or "") or opts in ("", "[]"):
                B.append((r["id"], r["resource_id"], r["stem"] or "", imgs))
        elif len(imgs) > len(refs):
            keep = [x for x in imgs if x in set(refs)]
            if keep and len(keep) < len(imgs):
                A.append((r["id"], r["resource_id"], imgs, keep))
    return A, B


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
    lim = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
    A, B = plan()
    print("A 裁多余图 %d 题；B 补占位 %d 题" % (len(A), len(B)))
    for qid, rid, imgs, keep in A[:lim]:
        print("  A #%s 卷#%s  %d → %d  %s" % (qid, rid, len(imgs), len(keep), keep[:3]))
    for qid, rid, stem, imgs in B[:lim]:
        print("  B #%s 卷#%s  %d 张  尾部：…%s" % (qid, rid, len(imgs), stem[-40:].replace("\n", " ")))
    if mode != "run":
        print("\n[dry] 加 run 写入"); return
    c = sqlite3.connect(DB)
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log = []
    for qid, rid, imgs, keep in A:
        c.execute("update questions set images=? where id=?", (json.dumps(keep, ensure_ascii=False), qid))
        log.append([qid, "化学配图裁多余", json.dumps(imgs, ensure_ascii=False)[:200],
                    json.dumps(keep, ensure_ascii=False)[:200], 1, ts])
    for qid, rid, stem, imgs in B:
        add = "".join(" 【IMG:%s】" % x for x in imgs)
        c.execute("update questions set stem=? where id=?", ((stem.rstrip() + add), qid))
        log.append([qid, "化学配图补占位", stem[-120:], add[:200], 1, ts])
    c.commit()
    with open(r"E:\jin\netclass\data\export\题库体检_修复留档.csv", "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(log)
    print("已写 A %d / B %d" % (len(A), len(B)))


if __name__ == "__main__":
    main()
