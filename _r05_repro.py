# -*- coding: utf-8 -*-
import sqlite3, sys, os, re
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
stem = c.execute("SELECT stem FROM questions WHERE id=1252759").fetchone()[0]
c.close()
print("=== STEM LINES ===")
for ln in stem.split("\n"):
    print(repr(ln))
print("\n=== CURRENT _tableize ===")
print(app._tableize(stem))

# 修复版逻辑离线推演
sep = re.compile(r'\s\|\s|\s\||\|\s')
def is_row(ln):
    s = (ln or '').strip()
    if s.count('|') < 2: return False
    if not (s.startswith('|') or s.endswith('|') or sep.search(s)): return False
    return True
lines = stem.split("\n")
for idx, ln in enumerate(lines):
    print(idx, is_row(ln), repr(ln))
