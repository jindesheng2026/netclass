# -*- coding: utf-8 -*-
import sqlite3, os, glob
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
print("=== .doc failed 卷 ===")
for r in c.execute("""SELECT id,name,path,parse_status,parse_msg FROM resources
  WHERE ext='.doc' AND parse_status='failed'""").fetchall():
    print(r)

# 各格式在池率 / 坏题率
print("\n=== 质量对比 ===")
for ext, tot, pool, bad in c.execute("""SELECT r.ext, COUNT(q.id),
  SUM(q.pickable=1), SUM(COALESCE(q.opts_bad,0)=1)
  FROM questions q JOIN resources r ON r.id=q.resource_id GROUP BY r.ext""").fetchall():
    print(f"  {ext}: 题 {tot} 在池率 {pool/tot*100:.1f}%  opts_bad {bad} ({bad/tot*100:.3f}%)")

# 缓存目录
from config import CACHE_DIR
print("\nCACHE_DIR:", CACHE_DIR, "存在:", os.path.isdir(CACHE_DIR))
if os.path.isdir(CACHE_DIR):
    dxs = glob.glob(os.path.join(CACHE_DIR, "*.docx"))
    sz = sum(os.path.getsize(x) for x in dxs)
    print(f"  缓存 docx {len(dxs)} 个, {sz/1024/1024:.0f} MB")
c.close()
