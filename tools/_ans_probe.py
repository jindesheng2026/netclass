"""探查：答案为空的 1,809 题，其 docx 原卷里能否取到答案。"""
import sqlite3, collections, os, re

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
rows = c.execute("""select q.id, q.resource_id, q.seq, q.stem, q.answer from questions q
  where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''""").fetchall()
print("空答案 %d 条，涉及 %d 卷" % (len(rows), len({r[1] for r in rows})))
cnt = collections.Counter(r[1] for r in rows)
print("每题最多的卷 top10:", cnt.most_common(10))

try:
    import docx
    print("python-docx 可用")
except ImportError:
    print("python-docx 缺失")
    raise SystemExit

for rid in [x[0] for x in cnt.most_common(2)]:
    p = c.execute("select path from resources where id=?", (rid,)).fetchone()[0]
    print("\n" + "=" * 30, rid, os.path.basename(p), "exists=", os.path.exists(p))
    if not os.path.exists(p):
        continue
    try:
        d = docx.Document(p)
    except Exception as e:
        print("  打开失败", e)
        continue
    paras = [x.text.strip() for x in d.paragraphs if x.text.strip()]
    print("  段落 %d，表格 %d" % (len(paras), len(d.tables)))
    idx = [i for i, t in enumerate(paras) if re.search(r"参考答案|答案与解析|【答案】|答案：", t)]
    print("  答案锚点段 %d，首个位置 %s" % (len(idx), idx[:5]))
    for i in idx[:2]:
        print("   >>", paras[i][:80])
        for j in range(i + 1, min(i + 4, len(paras))):
            print("      ", paras[j][:100])
