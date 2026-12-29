# -*- coding: utf-8 -*-
"""全库答案图排查：缺图能不能从「文件名里的卷号目录」捞回来，未闭合标记能不能补全"""
import os, re, csv, sqlite3, collections, json
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
c = sqlite3.connect(r"data/app.db")
rows = c.execute("SELECT id, resource_id, answer FROM questions WHERE answer LIKE '%【IMG%'").fetchall()

st = collections.Counter()
detail = []
for qid, rid, ans in rows:
    tokens = IMG.findall(ans)
    unclosed = ans.count("【IMG") - len(tokens)
    if unclosed:
        frag = ans[ans.rindex("【IMG"):]
        core = frag[5:].strip()
        # 缺的可能是末尾被截断的标记，先在「文件名卷号目录」和本题目录里找唯一前缀匹配
        m = re.match(r"p(\d+)_", core)
        srcs = [os.path.join("data/media", m.group(1))] if m else []
        srcs.append(os.path.join("data/media", str(rid)))
        hit = []
        for d in srcs:
            if not os.path.isdir(d):
                continue
            for f in os.listdir(d):
                if core and f.startswith(core) and os.path.splitext(f)[1].lower() in ALT:
                    hit.append((d, f))
            if hit:
                break
        st["未闭合"] += 1
        st["未闭合_可补全" if len(hit) == 1 else "未闭合_只能删"] += 1
        detail.append([qid, rid, "未闭合", core, hit[0][1] if len(hit) == 1 else "", ""])

    miss = []
    for fn in tokens:
        root = os.path.splitext(fn)[0]
        if any(os.path.exists(os.path.join("data/media", str(rid), root + e)) for e in ALT):
            continue
        m = re.match(r"p(\d+)_", fn)
        src = os.path.join("data/media", m.group(1)) if m else None
        found = None
        if src and os.path.isdir(src):
            for e in ALT:
                if os.path.exists(os.path.join(src, root + e)):
                    found = os.path.join(src, root + e)
                    break
        miss.append([fn, found])
    if miss:
        ok = sum(1 for _, f in miss if f)
        st["缺图题"] += 1
        st["缺图张"] += len(miss)
        st["可从同名卷号目录捞"] += ok
        st["无源"] += len(miss) - ok
        detail.append([qid, rid, "缺图", "%d张: 可捞%d 无源%d" % (len(miss), ok, len(miss) - ok),
                       "", "|".join(fn for fn, f in miss)])

print(dict(st))
with open(r"data\export\答案图修复_名单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "试卷rid", "类型", "详情", "可补成的文件名", "缺图清单"])
    w.writerows(detail)
print("名单", len(detail))
