"""①类证据：抽 doc / pdf 各 1 卷，打印「答案区该题号后面到底有什么」"""
import sqlite3, os, sys, re
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import textkit
DB = os.path.join(ROOT, "data", "app.db")
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

for ext in (".doc", ".pdf"):
    r = c.execute("""select r.id, r.path, r.name, count(*) n from questions q join resources r on q.resource_id=r.id
        where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))='' and r.ext=?
        group by r.id order by n desc limit 1""", (ext,)).fetchone()
    if not r:
        continue
    print("\n===== %s #%s %s  待补 %d 条" % (ext, r["id"], r["name"][:40], r["n"]))
    try:
        if ext == ".pdf":
            lines, _ = textkit.extract_pdf(r["path"])
        else:
            lines, _ = textkit.extract_doc(r["path"], cache_dir=os.path.join(ROOT, "data", "_doc_cache"))
        lines = [x if isinstance(x, str) else str(x) for x in lines]
    except Exception as e:
        print("  取文失败", e); continue
    t = "\n".join(lines)
    m = re.search(r"参考答案|答案与解析|【答案】", t)
    if not m:
        print("  该卷没有答案段")
        continue
    seg = t[m.start():]
    qs = [x["seq"] for x in c.execute("""select seq from questions where resource_id=?
        and cond_reason='答案误抓题干，已清空待补' and trim(coalesce(answer,''))='' order by seq limit 2""", (r["id"],))]
    hits = list(re.finditer(r"(?m)^\s*(\d{1,3})\s*[．.、]", seg))
    for no in qs:
        for i, mm in enumerate(hits):
            if int(mm.group(1)) == no:
                a = mm.end()
                b = hits[i + 1].start() if i + 1 < len(hits) else min(len(seg), a + 400)
                chunk = re.sub(r"\s+", " ", seg[a:b]).strip()
                print("  第 %d 题答案段（%d 字）：%s" % (no, len(chunk), chunk[:220]))
                break
