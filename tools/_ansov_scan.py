# -*- coding: utf-8 -*-
"""覆盖残缺答案：先分类 2,561 条「不同」里哪些是库里答案残缺，并核对答案卷引用的图片文件是否在库"""
import os, csv, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")

MEDIA = r"data/media"
IMG = re.compile(r"【IMG:([^】]+)】")
PUNCT = set("""，。、；：？！“”‘’（）()《》【】[]…—·,.;:?!"'`~/\\+=*^%$#@<>＝＋－×÷∠△⊥∥°．- """)

rows = list(csv.DictReader(open(r"data\export\答案反查_回填明细.csv", encoding="utf-8-sig")))
diff = [r for r in rows if r["是否一致"] == "不同"]


def skel(s):
    return "".join(ch for ch in IMG.sub("", s or "")
                   if not ch.isspace() and ch not in PUNCT)


def media_ok(rid, fn):
    root, ext = os.path.splitext(fn)
    d = os.path.join(MEDIA, str(rid))
    for e in (ext, ".png", ".wmf", ".emf"):
        if os.path.exists(os.path.join(d, root + e)):
            return True
    return False


stat = collections.Counter()
cands, knocks = [], []
for r in diff:
    lib, sheet = r["库里现有答案"], r["答案卷给出的答案"]
    ks, ss = skel(lib), skel(sheet)
    kimg, simg = IMG.findall(lib), IMG.findall(sheet)
    why = ""
    if kimg or len(ks) > 6:
        kind = "lib_has_content"
    elif not simg and len(ss) <= len(ks):
        kind = "sheet_no_better"
    elif kimg == [] and simg and len(ss) >= 6:
        kind = "lib_lost_imgs"
    elif len(ss) > len(ks) * 2 and len(ss) >= 6:
        kind = "lib_truncated"
    elif len(ss) > len(ks) and len(ss) >= 4:
        kind = "lib_shorter"
    else:
        kind = "lib_has_content"
    stat[kind] += 1
    if kind == "lib_has_content" or kind == "sheet_no_better":
        continue
    # 答案卷那一段其实是把题干抄了一遍（解析版常见的“答案：见题干”），比库里还差，弃
    st = skel(r["题干"])
    if st and (ss[:30] == st[:30] or st.startswith(ss[:20])):
        stat["sheet_is_stem"] += 1
        continue
    # 答案卷图片是否落在答案卷自己的 media 目录里
    ans_rid = int(r["答案卷rid"])
    ok = sum(1 for f in simg if media_ok(ans_rid, f))
    need_copy = [f for f in simg if not media_ok(int(r["试卷rid"]), f)]
    rec = [r["试卷rid"], r["试卷名"], r["答案卷rid"], r["题目id"], r["seq"], why or kind,
           len(kimg), len(simg), ok, len(simg) - ok, len(need_copy),
           (r["题干"] or "").replace("\n", " ")[:70],
           lib.replace("\n", " "), sheet.replace("\n", " ")]
    if ok == len(simg) or ok >= 1:
        cands.append(rec)
    else:
        knocks.append(rec)

print("不同", len(diff))
for k, v in stat.most_common():
    print("  %-16s %d" % (k, v))
print("可覆盖(图片齐/部分齐)", len(cands), "| 图片缺失弃用", len(knocks))

with open(r"data\export\答案覆盖_候选.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["试卷rid", "试卷名", "答案卷rid", "题目id", "seq", "判据", "库里图数", "答案卷图数",
                "答案卷图在盘", "缺图", "需复制", "题干", "库里答案", "答案卷答案"])
    w.writerows(cands)
with open(r"data\_ansov_drop.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["试卷rid", "答案卷rid", "题目id", "判据", "库里图数", "答案卷图数", "答案卷图在盘",
                "缺图", "需复制", "题干", "库里答案", "答案卷答案"])
    w.writerows(knocks)

import random
random.seed(5)
for x in random.sample(cands, min(10, len(cands))):
    print("\n卷%s 题%s [%s] %s" % (x[0], x[3], x[5], x[11]))
    print("  库:", x[12])
    print("  卷:", x[13])
