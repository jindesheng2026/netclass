"""把 logo 条族的水印图从题干里摘掉。

族来自 logo条族_全量.csv（同资源、同尺寸、几乎无黑字、图案重复）。
关键：删哪些以"组内出现最多的那个图案"为准（众数），并且要求该图案在组内
占比 >=60%，避免同尺寸里混着公式图被误删。

用法：
  python tools/clean_logo_bands.py            # 预演：只统计，不写库
  python tools/clean_logo_bands.py --apply
留档 data/export/logo条_清理留档.csv
"""
import argparse, csv, json, os, re, sqlite3, datetime, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

DB = r"E:\jin\netclass\data\app.db"
ROOT = r"E:\jin\netclass\data\media"
FAM = r"E:\jin\netclass\data\export\logo条族_全量.csv"
BAK = r"E:\jin\netclass\data\export\logo条_清理留档.csv"
IMG_REF = re.compile(r"【IMG:([^】]+)】")
TAIL = re.compile(r"[）\)\s，,。；;、]+$")


def dh(p):
    with Image.open(p) as im:
        im.load()
        g = im.convert("L").resize((24, 8), Image.LANCZOS)
        v = np.asarray(g, dtype=np.int16)
        return (v[:, 1:] > v[:, :-1]).reshape(-1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--min", type=int, default=4)
    a = ap.parse_args()

    fams = [f for f in csv.DictReader(open(FAM, encoding="utf-8-sig")) if int(f["图数"]) >= a.min]
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row

    drop = collections.defaultdict(set)
    skipped = 0
    for f in fams:
        rid, w, h = int(f["rid"]), int(f["w"]), int(f["h"])
        d = os.path.join(ROOT, str(rid))
        if not os.path.isdir(d):
            continue
        hs = []
        for fn in os.listdir(d):
            p = os.path.join(d, fn)
            try:
                with Image.open(p) as im:
                    if im.size != (w, h):
                        continue
                hs.append((fn, dh(p)))
            except Exception:
                continue
        if len(hs) < 4:
            continue
        cnt = collections.Counter(x[1].tobytes() for x in hs)
        ref_b, ref_n = cnt.most_common(1)[0]
        if ref_n / float(len(hs)) < 0.60:
            skipped += 1
            continue
        ref = np.frombuffer(ref_b, dtype=bool)
        for fn, v in hs:
            if int((v != ref).sum()) <= 10:
                drop[rid].add(fn)
    print("资源 %d，水印图 %d，图案不纯跳过族 %d" %
          (len(drop), sum(len(v) for v in drop.values()), skipped))

    rows, empty, hitq = [], 0, 0
    for rid, files in drop.items():
        for r in c.execute("SELECT id, stem, images FROM questions WHERE resource_id=?", (rid,)):
            refs = set(IMG_REF.findall(r["stem"] or ""))
            names = files | {re.sub(r"\.png$", ".wmf", x) for x in files}
            hit = refs & names
            if not hit:
                continue
            new = r["stem"] or ""
            for x in hit:
                new = new.replace("【IMG:%s】" % x, "")
            new = re.sub(r"[ \t]{2,}", " ", new)
            new = re.sub(r"\n{3,}", "\n\n", new).strip()
            new = TAIL.sub("", new).strip()
            try:
                imgs = json.loads(r["images"] or "[]")
            except Exception:
                imgs = []
            kept = [x for x in imgs if x not in files]
            if new == (r["stem"] or "") and len(kept) == len(imgs):
                continue
            hitq += 1
            if len(new) < 8:
                empty += 1
            rows.append([r["id"], rid, r["stem"], new, r["images"],
                         json.dumps(kept, ensure_ascii=False), ",".join(sorted(hit))])
            if a.apply:
                c.execute("UPDATE questions SET stem=?, images=? WHERE id=?",
                          (new, json.dumps(kept, ensure_ascii=False), r["id"]))
    print("涉及题 %d，删完不足 8 字 %d%s" % (hitq, empty, "" if a.apply else "（预演，未写库）"))
    if rows and a.apply:
        new = not os.path.exists(BAK)
        with open(BAK, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["question_id", "resource_id", "stem_原值", "stem_新值",
                            "images_原值", "images_新值", "删掉的图", "时间"])
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for x in rows:
                w.writerow(x + [ts])
        c.commit()
        print("已提交，留档", BAK)
    for x in rows[:3]:
        print("  #%s 删 %s" % (x[0], x[6][:70]))


if __name__ == "__main__":
    main()
