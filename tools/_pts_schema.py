import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
print("=== questions 列 ===")
for r in c.execute("PRAGMA table_info(questions)"):
    print(" ", r[1], r[2])
print()
print("=== 是否有 points/kp 相关表 ===")
for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(" ", r[0])
c.close()
