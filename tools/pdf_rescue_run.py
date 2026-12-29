# -*- coding: utf-8 -*-
"""对 D142/D143 出池题做 A 类公式裁图精修，成功者回池
  python tools\pdf_rescue_run.py scan|run
"""
import sys, os, csv, json, sqlite3, collections
sys.path.insert(0, r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass\tools")
import pymupdf, parser as P, pdf_rebuild as R

EXP = r"E:\jin\netclass\data\export"
DB = r"E:\jin\netclass\data\app.db"

def load_ids():
    ids = []
    for fn in ("公式摊平_运算符缺操作数_20261205.csv", "花括号塌陷_20261205.csv"):
        p = os.path.join(EXP, fn)
        if not os.path.exists(p): continue
        for row in csv.DictReader(open(p, encoding="utf-8-sig")):
            q = row.get("题id") or row.get("id")
            if q: ids.append(int(q))
    return list(dict.fromkeys(ids))

def main(write):
    c = sqlite3.connect(DB)
    ids = load_ids()
    info = {}
    for qid in ids:
        r = c.execute("select resource_id,seq,stem,pickable from questions where id=?", (qid,)).fetchone()
        if r: info[qid] = r
    byvol = collections.defaultdict(list)
    for qid, (rid, seq, stem, pk) in info.items():
        byvol[rid].append(qid)
    print(f"待处理 {len(info)} 题，分布在 {len(byvol)} 卷")

    rows, ok, skip = [], 0, 0
    for n, (rid, qids) in enumerate(byvol.items(), 1):
        try:
            path = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
            if not path.lower().endswith(".pdf"):
                skip += len(qids); continue
            doc = pymupdf.open(path); blocks = P._pdf_blocks(doc)
        except Exception as e:
            print(f"  卷{rid} 跳过：{e}"); skip += len(qids); continue
        outdir = os.path.join(r"E:\jin\netclass\data\media", str(rid)); os.makedirs(outdir, exist_ok=True)
        for qid in qids:
            rid_, seq, stem, pk = info[qid]
            if seq not in blocks: skip += 1; continue
            b, why = R.rebuild(doc, blocks, seq)
            if not b: skip += 1; continue
            names = []
            for i, (x0, x1, yy0, yy1) in enumerate(b["boxes"]):
                fn = f"f{rid}_{seq}_{i}.png"
                b["pg"].get_pixmap(clip=pymupdf.Rect(x0 - 10, yy0 - 3, x1 + 10, yy1 + 3), dpi=300).save(
                    os.path.join(outdir, fn))
                names.append(fn)
            new = (b["pre"] + " " + "\n".join("【IMG:%s】" % n for n in names)
                   + (" " + b["post"] if b["post"] else "")).strip()
            rows.append([qid, rid, seq, (stem or "").replace("\n", " / ")[:150], new, pk])
            if write:
                c.execute("update questions set stem=?, images=?, pickable=1 where id=?",
                          (new, json.dumps(names, ensure_ascii=False), qid))
            ok += 1
        if n % 10 == 0: print(f"  ...{n}/{len(byvol)} 卷，已修 {ok}")
    if write:
        c.commit()
        p = os.path.join(EXP, "PDF公式裁图精修_20261205.csv")
        with open(p, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(["题id", "卷id", "seq", "原题干", "新题干", "原pickable"]); w.writerows(rows)
        print(f"已写库 {ok} 题，跳过 {skip}，清单 {p}")
    else:
        print(f"可修 {ok}，跳过 {skip}")

if __name__ == "__main__":
    main(sys.argv[1] == "run")
