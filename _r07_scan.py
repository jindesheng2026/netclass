# -*- coding: utf-8 -*-
import sqlite3, re, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app

sep = re.compile(r'\s\|\s|\s\||\|\s')
def is_row(ln):
    s = (ln or '').strip()
    if s.count('|') < 2: return False
    if not (s.startswith('|') or s.endswith('|') or sep.search(s)): return False
    return True

c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
rows = cur.execute("SELECT id, qtype, stem, analysis FROM questions").fetchall()
c.close()

total_row = 0          # 含连续表块的题
block_cur_ok = 0       # 当前逻辑能转（列齐或表头少列）
block_misalign = 0     # 列不齐且非表头少列 → 当前踢出表头/错表
tail_empty = 0         # 数据行以 | 结尾（尾空被剥）
mis = []
for qid, qt, stem, ana in rows:
    hit = False
    for field, txt in (("stem", stem or ""), ("analysis", ana or "")):
        lines = txt.split("\n")
        i = 0
        while i < len(lines):
            if is_row(lines[i]):
                j, block = i, []
                while j < len(lines) and is_row(lines[j]):
                    block.append(lines[j]); j += 1
                if len(block) >= 2:
                    widths = [len(b.strip().strip('|').split('|')) for b in block]
                    n = max(widths)
                    if len(set(widths)) > 1:
                        if not (min(widths) == n - 1 and widths[0] == n - 1):
                            block_misalign += 1
                            if len(mis) < 40:
                                mis.append((qid, field, widths, [b[:40] for b in block]))
                        else:
                            block_cur_ok += 1
                    else:
                        block_cur_ok += 1
                    if any(b.strip().endswith('|') for b in block):
                        tail_empty += 1
                    hit = True
                i = j
            else:
                i += 1
    if hit: total_row += 1

print("含连续表块题:", total_row)
print("列齐/表头少列(当前可转):", block_cur_ok)
print("列不齐被踢/错表候选:", block_misalign)
print("含尾|行的块:", tail_empty)
print("\n--- 列不齐样本 ---")
for x in mis[:20]:
    print(x[0], x[1], x[2])
