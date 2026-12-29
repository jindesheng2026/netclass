import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = c.cursor()
r = cur.execute("SELECT options,analysis,images FROM questions WHERE id=1895507").fetchone()
print("OPT", r[0])
print("IMG", r[2])
a = r[1]
m = re.search(r"故选[：:]?\s*[A-DＡ-Ｄ][．.。]?", a)
print("故选 match:", m.group(0) if m else None)
if m:
    keep = a[:m.end()].rstrip("．.。 ")+"．"
    print("TAIL:", repr(a[m.end():]))
    print("KEEP tail:", repr(keep[-40:]))
