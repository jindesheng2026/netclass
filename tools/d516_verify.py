# -*- coding: utf-8 -*-
import sqlite3, os, csv, re, ast, collections, json
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row

rows = []
with open(os.path.join(ROOT, "data", "export", "d516_fix_stemans.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append(r)

fix = [r for r in rows if r["sev"] == "0"]
IMG_OK = re.compile(u'【IMG:[^】\\n]{1,160}】')
IMG_ANY = u'【IMG:'
bad_len, bad_ans, bad_img, keep_img = [], [], [], []
for r in fix:
    qid = int(r["qid"])
    db = con.execute("SELECT stem,answer,options,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    patch = ast.literal_eval(r["patch"]) if r["patch"] else {}
    new_stem = patch.get("stem", db["stem"])
    flat = re.sub(u'\\s+', u'', new_stem)
    if len(flat) < 8: bad_len.append(qid)
    if not (db["answer"] or "").strip(): bad_ans.append(qid)
    n_bad = new_stem.count(IMG_ANY) - len(IMG_OK.findall(new_stem))
    if n_bad > 0: bad_img.append((qid, n_bad))
    if IMG_ANY in new_stem: keep_img.append(qid)

print("fix 总数:", len(fix))
print("  新题干<8字:", len(bad_len), bad_len[:10])
print("  原答案空:", len(bad_ans), bad_ans[:10])
print("  IMG 未闭合:", len(bad_img), bad_img[:10])
print("  保留图的题:", len(keep_img))

ans_kind = collections.Counter()
for r in fix:
    a = r["answer"].strip()
    if re.match(u'^[\\d\\.\\-]+$', a): ans_kind["纯数字"] += 1
    elif re.search(u'[cm²㎡s分厘毫克]', a): ans_kind["带单位"] += 1
    elif re.search(u'[①②③④⑤⑥⑦⑧⑨⑩]', a): ans_kind["序号组合"] += 1
    elif re.match(u'^[A-D]+$', a): ans_kind["选项字母"] += 1
    else: ans_kind["文字/其他"] += 1
print("  答案形态:", dict(ans_kind))

print("\n--- 文字/其他答案 fix 清单 ---")
for r in fix:
    a = r["answer"].strip()
    if not (re.match(u'^[\\d\\.\\-]+$', a) or re.search(u'[cm²㎡s分厘毫克]', a)
            or re.search(u'[①②③④⑤⑥⑦⑧⑨⑩]', a) or re.match(u'^[A-D]+$', a)):
        print(" #", r["qid"], "ans:", a[:20], "| 旧:", r["stem_old"][:40])
con.close()
