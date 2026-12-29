import os, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
qs = c.execute("SELECT * FROM questions WHERE resource_id=736948 ORDER BY seq").fetchall()
print("卷内题数", len(qs))
for q in qs:
    a = (q["answer"] or "").strip()
    an = q["analysis"] or ""
    m = re.findall(r'故答案为[：:]?\s*([^\n。．；]{1,30})', an)
    flag = ""
    if m and a and m[-1].strip() != a:
        flag = "  <<< 解析说 " + m[-1].strip()
    print("q%d seq%s %s | ans=%-12s | 解析答案=%-10s%s" % (q["id"], q["seq"], q["qtype"][:4], a[:12], (m[-1][:10] if m else "-"), flag))
