"""清除营销水印图的题目引用（二维码 / 标语条 / 机构 logo 条）。

用法：
  python tools/clean_marketing_images.py --list 文件.txt [--apply]
  python tools/clean_marketing_images.py --ids 1257873 --files p16935_p22_2.png,p16935_p21_1.png [--apply]

只改 questions.stem 与 questions.images，不动物理图片文件；
每次执行把原值写入 data/export/营销图_清理留档.csv，按 question_id 可回滚。
"""
import argparse, csv, json, os, re, sqlite3, sys, datetime

DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\export\营销图_清理留档.csv"
IMG_REF = re.compile(r"【IMG:([^】]+)】")
TAIL_JUNK = re.compile(r"[）\)\s，,。；;、]+$")


def clean_stem(stem, drop):
    if not stem:
        return stem, []
    removed = []
    def repl(m):
        name = m.group(1)
        if name in drop:
            removed.append(name)
            return ""
        return m.group(0)
    out = IMG_REF.sub(repl, stem)
    if removed:
        out = re.sub(r"[ \t]+\n", "\n", out)
        out = re.sub(r"[ \t]{2,}", " ", out)
        out = TAIL_JUNK.sub(lambda m: m.group(0) if m.group(0).strip() in ("。",) else "", out.strip())
        out = out.strip()
    return out, removed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="")
    ap.add_argument("--files", default="")
    ap.add_argument("--list", default="")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    targets = {}
    if a.list:
        with open(a.list, encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 2 and parts[0].isdigit():
                    targets[int(parts[0])] = set(parts[1].split(","))
    if a.ids:
        drop = set(x.strip() for x in a.files.split(",") if x.strip())
        for q in a.ids.split(","):
            if q.strip().isdigit():
                targets[int(q.strip())] = drop
    if not targets:
        print("没有目标，退出")
        return

    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = []
    changed = 0
    for qid, drop in targets.items():
        r = c.execute("SELECT id, resource_id, stem, options, images FROM questions WHERE id=?", (qid,)).fetchone()
        if not r:
            print("跳过不存在的题", qid)
            continue
        new_stem, removed = clean_stem(r["stem"] or "", drop)
        new_opts, removed2 = clean_stem(r["options"] or "", drop)
        removed = removed + [x for x in removed2 if x not in removed]
        try:
            imgs = json.loads(r["images"] or "[]")
        except Exception:
            imgs = []
        new_imgs = [x for x in imgs if x not in drop]
        if new_stem == (r["stem"] or "") and new_opts == (r["options"] or "") and len(new_imgs) == len(imgs):
            continue
        rows.append([qid, r["resource_id"], r["stem"], r["images"], new_stem, json.dumps(new_imgs, ensure_ascii=False),
                     ",".join(sorted(set(removed))), new_opts])
        changed += 1
        if a.apply:
            c.execute("UPDATE questions SET stem=?, options=?, images=? WHERE id=?",
                      (new_stem, new_opts, json.dumps(new_imgs, ensure_ascii=False), qid))
    print("待清理 %d 题，实际改动 %d 题%s" % (len(targets), changed, "" if a.apply else "（预览，未写入）"))
    if rows and a.apply:
        newfile = not os.path.exists(BAK)
        with open(BAK, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if newfile:
                w.writerow(["question_id", "resource_id", "stem_原值", "images_原值", "stem_新值", "images_新值", "删除的图", "options_新值", "时间"])
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for row in rows:
                w.writerow(row + [ts])
        print("留档:", BAK)
    if a.apply:
        c.commit()
        print("已提交")


if __name__ == "__main__":
    main()
