# -*- coding: utf-8 -*-
import sqlite3, re, sys, os, json
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")

sep = re.compile(r'\s\|\s|\s\||\|\s')

def is_row(ln):
    s = (ln or '').strip()
    if s.count('|') < 2: return False
    if not (s.startswith('|') or s.endswith('|') or sep.search(s)): return False
    return True

def blocks(txt):
    lines = txt.split("\n"); out=[]; i=0
    while i < len(lines):
        if is_row(lines[i]):
            j, blk = i, []
            while j < len(lines) and is_row(lines[j]):
                blk.append(lines[j]); j+=1
            if len(blk)>=2: out.append(blk)
            i=j
        else: i+=1
    return out

def old_turn(blk):
    rows=[[c.strip() for c in b.strip().strip('|').split('|')] for b in blk]
    if min(len(r) for r in rows)<2 or max(len(r) for r in rows)>12: return False
    w=[len(r) for r in rows]; n=max(w)
    if len(set(w))>1:
        if not (min(w)==n-1 and w[0]==n-1): return False
    return True

def new_turn(blk):
    rows=[[c.strip() for c in b.split('|')] for b in blk]
    if min(len(r) for r in rows)<2 or max(len(r) for r in rows)>12: return False
    w=[len(r) for r in rows]; n=max(w)
    if len(set(w))>1:
        if n-min(w)>1: return False
    return True

c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900)
c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("SELECT id,stem,analysis FROM questions").fetchall()
c.close()

old_only=[]; new_only=[]; changed=0; total_blk=0
for qid, stem, ana in rows:
    for field, txt in (("stem",stem or ""),("analysis",ana or "")):
        for blk in blocks(txt):
            total_blk+=1
            o=old_turn(blk); n=new_turn(blk)
            if o and not n: old_only.append((qid,field,[b[:60] for b in blk]))
            elif n and not o: new_only.append((qid,field,[b[:60] for b in blk]))
            if o!=n: changed+=1

print("表块总数:", total_blk)
print("状态变化块:", changed)
print("旧转新不转(回归丢失):", len(old_only))
print("旧不转新转(新修复):", len(new_only))
json.dump(old_only, open(r"E:\jin\netclass\data\_r14_oldonly.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(new_only, open(r"E:\jin\netclass\data\_r14_newonly.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n--- 旧转新不转 样本 ---")
for x in old_only[:15]: print(x[0],x[1],x[2])
print("\n--- 新转 样本 ---")
for x in new_only[:15]: print(x[0],x[1],x[2])
