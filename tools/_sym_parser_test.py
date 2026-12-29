import os, sys, sqlite3, collections
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for rid in (736727, 734963, 736459, 736361, 729718, 728788):
    p = c.execute("SELECT path, name FROM resources WHERE id=?", (rid,)).fetchone()
    lines, imgs = textkit.extract_text_lines(p["path"])
    t = "\n".join(lines)
    n = collections.Counter({k: t.count(k) for k in "¹£≤≠¥÷" if k in t})
    print("="*60)
    print(rid, p["name"][:40], dict(n))
    for ln in lines:
        if any(k in ln for k in "≠≤"):
            print("   ", ln[:90])
            break
