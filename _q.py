import json, sqlite3
det = json.load(open(r"E:\jin\netclass\data\export\_rows_expand_det.json", encoding="utf-8"))
empty = [d for d in det if not (d["text"] or "").strip()]
print("空文本条目", len(empty))
noneq = [d for d in det if d["q_old"] is None]
print("原归属无题号", len(noneq), [(d["rid"], d["page"], d["text"], d["q_new"]) for d in noneq[:6]])
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db"); conn.execute("PRAGMA busy_timeout=300000")
n = conn.execute("select count(*) from resources where subject=?" and "select count(*) from resources where subject=?" , None) if False else None
tot = conn.execute("select count(*), sum(page_count) from resources where subject=? and parse_status=? and question_count>0", ("数学", "parsed")).fetchone()
print("数学卷", tot[0], "总页", tot[1], "均页 %.1f" % (tot[1] / tot[0]))
print("外推改归属 下限 %.0f 上限 %.0f" % (tot[1] * 0.151, tot[1] * 0.19))
