import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
print("points 非空:", c.execute("SELECT COUNT(*) FROM questions WHERE points IS NOT NULL AND points<>''").fetchone()[0])
print("kp 非空:", c.execute("SELECT COUNT(*) FROM questions WHERE kp IS NOT NULL AND kp<>''").fetchone()[0])
print("sub 非空:", c.execute("SELECT COUNT(*) FROM questions WHERE sub IS NOT NULL AND sub<>''").fetchone()[0])
print()
for r in c.execute("SELECT points, kp, sub FROM questions WHERE (points IS NOT NULL AND points<>'') LIMIT 6"):
    print(" points=%r kp=%r sub=%r" % (r["points"], r["kp"], r["sub"]))
print()
print("=== kp_dict ===")
for r in c.execute("PRAGMA table_info(kp_dict)"):
    print(" ", r[1], r[2])
print("行数:", c.execute("SELECT COUNT(*) FROM kp_dict").fetchone()[0])
for r in c.execute("SELECT * FROM kp_dict LIMIT 5"):
    print(" ", dict(r))
c.close()
