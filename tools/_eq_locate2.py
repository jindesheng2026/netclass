# -*- coding: utf-8 -*-
"""A 类：文本层里该题位是否真有公式内容（决定能否自动重写）"""
import os, re, json, sqlite3
import fitz
os.chdir(r"E:\jin\netclass")

A = json.load(open(r"data\_eqempty_scan.json", encoding="utf-8"))["A"]
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
pages_cache, out = {}, []
NEXT = r"(?:%d|[（(][一二三四]?[）)]?\s*[一二三四五]|二、|三、)"
for x in A:
    rid = x["rid"]
    if rid not in pages_cache:
        r = c.execute("SELECT path, ext FROM resources WHERE id=?", (rid,)).fetchone()
        pages_cache[rid] = None
        if r and r["ext"] == ".pdf":
            try:
                doc = fitz.open(r["path"])
                pages_cache[rid] = [re.sub(r"\s+", " ", p.get_text()) for p in doc]
                doc.close()
            except Exception:
                pass
    pages = pages_cache[rid]
    q = c.execute("SELECT seq, stem, answer FROM questions WHERE id=?", (x["qid"],)).fetchone()
    seq = q["seq"] or 0
    ans = (q["answer"] or "").strip()
    seg = ""
    if pages and seq:
        pat = re.compile(r"(?<![\d.])%d[．.、]\s*(?:[（(]\s*\d+\s*分\s*[）)])?" % seq)
        for p in pages:
            m = pat.search(p)
            if m:
                nxt = re.compile(NEXT % (seq + 1)).search(p, m.end())
                seg = p[m.start(): nxt.start() if nxt else m.start() + 160]
                break
    body = re.sub(r"^%d[．.、]\s*(?:[（(]\s*\d+\s*分\s*[）)])?" % seq, "", seg).strip() if seg else ""
    has_math = bool(re.search(r"[0-9a-zA-Z＋\-−×÷/^（）()²³√∠△]", body)) and len(body) >= 8
    out.append({"qid": x["qid"], "rid": rid, "seq": seq, "ans": ans,
                "seg": body[:120], "ok": has_math})
ok = [y for y in out if y["ok"]]
ok_ans = [y for y in ok if y["ans"]]
print("A 类 %d 题" % len(out))
print("  题号定位成功：%d 题" % sum(1 for y in out if y["seg"]))
print("  其中文本层真有公式（可自动重写）：%d 题 / %d 卷" % (len(ok), len({y['rid'] for y in ok})))
print("  可自动重写且有答案：%d 题" % len(ok_ans))
print("  文本层此题位为空（公式是图片，只能肉眼读图）：%d 题" % sum(1 for y in out if y["seg"] and not y["ok"]))
json.dump(out, open(r"data\_eq_locate2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for y in ok_ans[:6]:
    print("   #%s rid=%s seq=%s | %s | 答 %s" % (y["qid"], y["rid"], y["seq"], y["seg"][:70], y["ans"][:12]))
