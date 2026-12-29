# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

# 1. 备份表是否存在、结构、行数
tabs=[r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%bak%' ORDER BY name")]
print("备份表清单:")
for t in tabs: print("  ",t)

print("\n=== _p07_bak ===")
try:
    cols=[r[1] for r in c.execute("PRAGMA table_info(_p07_bak)")]
    print("列:",cols)
    n=c.execute("SELECT COUNT(*) FROM _p07_bak").fetchone()[0]
    print("总行数:",n)
    # 字段分布
    for fld in [r['field'] for r in c.execute("SELECT DISTINCT field FROM _p07_bak ORDER BY field")]:
        cnt=c.execute("SELECT COUNT(*) FROM _p07_bak WHERE field=?",(fld,)).fetchone()[0]
        ids=c.execute("SELECT COUNT(DISTINCT id) FROM _p07_bak WHERE field=?",(fld,)).fetchone()[0]
        print(f"  field={fld}: {cnt} 行 / {ids} 题")
    distinct=c.execute("SELECT COUNT(DISTINCT id) FROM _p07_bak").fetchone()[0]
    print("覆盖题数(distinct id):",distinct)
    # 时间戳范围
    ts=c.execute("SELECT MIN(ts),MAX(ts) FROM _p07_bak").fetchone()
    print("ts 范围:",ts[0],"~",ts[1])
except Exception as e:
    print("读取失败:",repr(e))
c.close()
