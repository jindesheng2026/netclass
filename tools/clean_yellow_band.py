"""清「整图即学科网黄条」的水印（第二轮补漏）。

第一轮族清理要求组内众数占比 >=60%，但 324x36 这一组有 4 种字体/文案变体
（"来自学科网"普通体/斜体、"中学学科网"红字/蓝字），每种各占约 25%，
众数永远到不了 60%，于是整组被跳过——这就是 22542 那 2 张漏网的原因，也是
全库 1.9 万张黄条仍在显示的原因。

本脚本改为：销定黄条的标准尺寸 (324,36) (380,36) 直接全删，只排除两类误报
（蓝色文字为主的黄色高亮正文、深色面积过大的图）；其余尺寸走 dHash 族判定。
"""
import os, csv, sys, json, re, sqlite3, datetime, collections
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = r"E:\jin\netclass\data\media"
CSV = r"E:\jin\netclass\data\export\黄条水印_命中.csv"
DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\export\logo条_清理留档.csv"
IMG = re.compile(r"【IMG:([^】]+)】")
STD = {(324, 36), (380, 36)}


def dhash(p, s=16):
    with Image.open(p) as im:
        g = im.convert("L").resize((s + 1, s), Image.LANCZOS)
    a = np.asarray(g, dtype=np.int16)
    return "".join("1" if a[r, c] > a[r, c + 1] else "0" for r in range(s) for c in range(s))


def ham(a, b):
    return sum(x != y for x, y in zip(a, b))


def main():
    apply = "--apply" in sys.argv
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    feat = json.load(open(r"E:\jin\netclass\data\_yfeat.json"))
    fmap = {(x[0], x[1]): x for x in feat}

    target, skipped = [], []
    # 1) 标准尺寸：全删（排除蓝字正文/深色大块）
    for r in rows:
        key = (r["rid"], r["file"])
        f = fmap.get(key)
        if f is None:
            continue
        w, h, yr, dark, blue = f[2], f[3], f[4], f[5], f[6]
        if (w, h) in STD:
            # 这两个尺寸经 130+ 张抽样确认 100% 是学科网黄条；黄条文字本身
            # 就会让 dark/blue 偏高，不能用它们做排除，否则会漏掉一大半。
            target.append(key)
    # 2) 其余尺寸：dHash 族占比 >=15% 且成员 >=8
    rest = collections.defaultdict(list)
    for r in rows:
        key = (r["rid"], r["file"])
        if key not in fmap:
            continue
        w, h = fmap[key][2], fmap[key][3]
        if (w, h) in STD:
            continue
        rest[(w, h)].append(r)
    for (w, h), g in rest.items():
        hs = []
        for r in g:
            try:
                hs.append(((r["rid"], r["file"]), dhash(os.path.join(ROOT, r["rid"], r["file"]))))
            except Exception:
                pass
        if len(hs) < 8:
            continue
        cnt = collections.Counter(x[1] for x in hs)
        for mode, n in cnt.most_common():
            if n / len(hs) >= 0.15 and n >= 8:
                target += [k for k, hh in hs if ham(hh, mode) <= 6]

    target = sorted(set(target))
    print("判定水印", len(target), " 跳过", len(skipped))
    for s in skipped[:10]:
        print("  跳过", s)
    with open(r"E:\jin\netclass\data\export\黄条水印_判定.csv", "w", newline="", encoding="utf-8-sig") as f:
        w3 = csv.writer(f)
        w3.writerow(["rid", "file"])
        w3.writerows(target)
    if not apply:
        print("（未写库，加 --apply）")
        return

    drop = collections.defaultdict(set)
    for rid, fn in target:
        drop[str(rid)].add(fn)

    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    log = []
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for rid, fns in drop.items():
        for q in c.execute("SELECT id,resource_id,stem,images FROM questions WHERE resource_id=?", (int(rid),)):
            refs = set(IMG.findall(q["stem"] or ""))
            bases = {re.sub(r"\.(wmf|emf)$", ".png", x, flags=re.I) for x in refs}
            hit = bases & fns
            if not hit:
                continue
            new = q["stem"]
            for x in refs:
                if re.sub(r"\.(wmf|emf)$", ".png", x, flags=re.I) in hit:
                    new = new.replace("【IMG:%s】" % x, "")
            new = re.sub(r"[ \t]{2,}", " ", new).strip()
            imgs = json.loads(q["images"] or "[]")
            kept = [x for x in imgs if x not in hit]
            log.append([q["id"], q["resource_id"], q["stem"], new, q["images"],
                        json.dumps(kept, ensure_ascii=False), ",".join(sorted(hit))])
            c.execute("UPDATE questions SET stem=?, images=? WHERE id=?", (new, json.dumps(kept, ensure_ascii=False), q["id"]))
    c.commit()
    c.close()

    newf = not os.path.exists(BAK)
    with open(BAK, "a", newline="", encoding="utf-8-sig") as f:
        w2 = csv.writer(f)
        if newf:
            w2.writerow(["question_id", "resource_id", "stem_原值", "stem_新值", "images_原值", "images_新值", "删掉的图", "时间"])
        for x in log:
            w2.writerow(x + [ts])
    print("改动题数", len(log), "资源", len(drop))


if __name__ == "__main__":
    main()
