"""①类剩余 1194 条：看能不能从题干内联括号里取到答案（原卷把答案填在题上）"""
import sqlite3, re, collections
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("""select q.id, q.qtype, q.stem, q.options, r.ext from questions q
   join resources r on q.resource_id=r.id
   where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''""").fetchall()
print("剩余 %d，题型 %s" % (len(rows), collections.Counter(r["qtype"] for r in rows).most_common()))

hit = [r for r in rows if re.search(r"[（(]\s*([A-H])\s*[）)]", r["stem"] or "")]
print("题干内联单字母括号（疑似原卷已填答案）：%d" % len(hit))
for r in hit[:8]:
    s = r["stem"] or ""
    m = re.search(r"[（(]\s*([A-H])\s*[）)]", s)
    print("  #%s %s %s | ...%s..." % (r["id"], r["ext"], r["qtype"], s[max(0, m.start() - 45):m.end() + 15].replace("\n", "⏎")))

# 题干里含「故答案为」「答案：」的，说明答案混在题干
mix = [r for r in rows if re.search(r"故答案为|答案[：:]", r["stem"] or "")]
print("\n题干里混着答案字样：%d" % len(mix))
for r in mix[:5]:
    s = r["stem"] or ""
    m = re.search(r"故答案为|答案[：:]", s)
    print("  #%s | ...%s..." % (r["id"], s[max(0, m.start() - 60):m.start() + 60].replace("\n", "⏎")))
