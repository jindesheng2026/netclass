# -*- coding: utf-8 -*-
"""A 类 182 题：能否在源 PDF 文本层按卷内题号定位到题干（可行性实测）"""
import os, re, json, sqlite3
import fitz
os.chdir(r"E:\jin\netclass")

A = json.load(open(r"data\_eqempty_scan.json", encoding="utf-8"))["A"]
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
cache, res = {}, []
for x in A:
    rid = x["rid"]
    if rid not in cache:
        r = c.execute("SELECT path, ext FROM resources WHERE id=?", (rid,)).fetchone()
        if not r or r["ext"] != ".pdf":
            cache[rid] = None
        else:
            try:
                doc = fitz.open(r["path"])
                cache[rid] = [re.sub(r"\s+", " ", p.get_text()) for p in doc]
                doc.close()
            except Exception:
                cache[rid] = None
    pages = cache[rid]
    q = c.execute("SELECT seq, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
    seq, stem, ans = q["seq"], q["stem"] or "", (q["answer"] or "").strip()
    # 题干里的非公式残片（中文/字母）作为锚
    anchor = re.sub(r"[＝=．.勾勒计算：\s【】]", "", stem)[:8]
    hit = False
    if pages and seq:
        pat = re.compile(r"(?<!\d)%d[．.、]\s*(?:（\s*\d+\s*分\s*）)?" % seq)
        for p in pages:
            m = pat.search(p)
            if m and (not anchor or anchor[:4] in p[m.start(): m.start() + 90]):
                hit = True
                break
    res.append({"qid": x["qid"], "rid": rid, "seq": seq, "anchor": anchor, "hit": hit,
                "has_ans": bool(ans), "pdf": pages is not None})
print("A 类 %d 题" % len(res))
print("  源是 PDF：%d 题 / %d 卷" % (sum(1 for r in res if r["pdf"]), len({r['rid'] for r in res if r['pdf']})))
print("  能在文本层按题号+残片定位：%d 题 / %d 卷"
      % (sum(1 for r in res if r["hit"]), len({r['rid'] for r in res if r['hit']})))
print("  定位不到（题号错位或无文本层）：%d 题" % sum(1 for r in res if not r["hit"]))
print("  有答案可做交叉校验：%d 题" % sum(1 for r in res if r["has_ans"]))
print("  定位成功且有答案：%d 题" % sum(1 for r in res if r["hit"] and r["has_ans"]))
json.dump(res, open(r"data\_eq_locate.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in [y for y in res if y["hit"]][:5]:
    print("  样例 #%s rid=%s seq=%s 锚=%s" % (r["qid"], r["rid"], r["seq"], r["anchor"]))
