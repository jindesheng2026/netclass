# -*- coding: utf-8 -*-
import sqlite3, re, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
sep = re.compile(r'\s\|\s|\s\||\|\s')
def is_row(ln):
    s = (ln or '').strip()
    if s.count('|') < 2: return False
    if not (s.startswith('|') or s.endswith('|') or sep.search(s)): return False
    return True
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
for qid in (19482, 9896, 2856, 2503, 1245):
    r = c.execute("SELECT id,field_check FROM questions WHERE id=?", (qid,)).fetchone() if False else None
    row = c.execute("SELECT id,stem,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not row: continue
    print("="*12, row[0])
    for field, txt in (("stem", row[1] or ""), ("analysis", row[2] or "")):
        lines = txt.split("\n"); i=0
        while i < len(lines):
            if is_row(lines[i]):
                j, block = i, []
                while j < len(lines) and is_row(lines[j]):
                    block.append(lines[j]); j+=1
                if len(block)>=2:
                    widths=[len(b.strip().strip('|').split('|')) for b in block]
                    if len(set(widths))>1:
                        print(f"  [{field}] widths={widths}")
                        for b in block: print("   |", b[:80])
                i=j
            else: i+=1
c.close()
