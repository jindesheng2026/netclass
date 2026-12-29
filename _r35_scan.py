# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")

CJK = re.compile(r'[\u4e00-\u9fff]')
TOK = re.compile(r'^[0-9A-Za-z\.\-−+×÷=/()（）\[\]]+$')

def tok(s):
    return [t for t in s.split() if t]

def is_formula_row(s):
    s = (s or '').strip()
    if not s or 'IMG' in s or CJK.search(s): return False
    if '=' in s or '/' in s: return False   # 口算行/已线性分式行不算分子分母
    ts = tok(s)
    if not ts: return False
    return all(TOK.match(t) for t in ts)

def blocks(txt):
    """返回 (上, 中, 下) 三行块列表"""
    if not txt: return []
    lines = [x.strip() for x in txt.split('\n')]
    out = []
    for i in range(1, len(lines)-1):
        up, mid, dn = lines[i-1], lines[i], lines[i+1]
        if '=' not in mid: continue
        if CJK.search(mid): continue            # 中行带整句中文叙述 → 排除
        if len(mid) > 16: continue
        if not is_formula_row(up) or not is_formula_row(dn): continue
        if len(tok(up)) != len(tok(dn)): continue
        if not (1 <= len(tok(up)) <= 4): continue
        out.append((up, mid, dn))
    return out

c = sqlite3.connect(r"data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
rows = c.execute("SELECT id,stem,analysis FROM questions WHERE pickable=1").fetchall()

hit_q = {}
blk = 0
for qid, stem, ana in rows:
    bs = blocks(stem) + blocks(ana)
    if bs:
        hit_q[qid] = bs
        blk += len(bs)

print("pickable 池内命中题:", len(hit_q), " 分式块:", blk)

# 按 token 数分桶
from collections import Counter
tk = Counter(len(tok(b[0])) for v in hit_q.values() for b in v)
print("分子token数分布:", dict(tk))

# 抽样 24 条
for k, (qid, bs) in enumerate(list(hit_q.items())[:24]):
    print(f"\n#{qid} 块数{len(bs)}")
    for up, mid, dn in bs[:3]:
        print(f"  上[{up}] 中[{mid}] 下[{dn}]")
c.close()
