# -*- coding: utf-8 -*-
import sqlite3, os, re, ast, csv
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
bak = con.execute("SELECT id FROM _d513_bak WHERE ts=(SELECT MAX(ts) FROM _d513_bak)").fetchall()
nums = re.compile(u'\d+')
bad = []
for b in bak:
    db = con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (b["id"],)).fetchone()
    ans = (db["answer"] or "").strip()
    segs = [s for s in re.split(u'\s+', ans) if s]
    has_alpha = bool(re.search(u'[A-Za-z²³]', ans))
    n_num = len(nums.findall(ans))
    # 碎片：>=3 段空格分隔，或 字母+>=2 数字串混杂，或答案>18字且无中文
    if (len(segs) >= 3) or (has_alpha and n_num >= 2) or (len(ans) > 18 and not re.search(u'[一-鿿]', ans)):
        bad.append((b["id"], ans[:30], len(segs), has_alpha, n_num, bool((db["analysis"] or "").strip())))
print("碎片候选:", len(bad), "/", len(bak))
for x in bad:
    print(" #", x[0], "ans:", x[1], "| 段:", x[2], "字母:", x[3], "数字串:", x[4], "解析:", x[5])
con.close()
