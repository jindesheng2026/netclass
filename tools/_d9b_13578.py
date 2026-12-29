# -*- coding: utf-8 -*-
"""核查 #13578 是否为答案：打印题干（图替换为〔图〕）+ 与 #13577 的关系 + 同卷其它题"""
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
con.row_factory = sqlite3.Row
r = con.execute("""SELECT id, resource_id, seq, src_seq, qtype, stem, answer, analysis, has_answer, pickable,
                          score, difficulty FROM questions WHERE id=13578""").fetchone()
print('字段:', dict(r) | {'stem': '...'})
s = r['stem']
s2 = re.sub(r'【IMG:[^】]+】', '〔图〕', s)
print('\n字数', len(s), '图数', s.count('【IMG:'), '〔图〕后长度', len(s2))
print('\n===== 前 1500 字 =====\n', s2[:1500])
print('\n===== 后 800 字 =====\n', s2[-800:])

# 卷内全部题序
print('\n===== 卷 31777 题序一览 =====')
for q in con.execute("""SELECT id, seq, src_seq, qtype, length(stem) L,
       (length(stem)-length(replace(stem,'【IMG:','')))/6 nimg,
       has_answer, pickable, substr(replace(replace(stem,'【IMG:',''),'】',''),1,60) head
       FROM questions WHERE resource_id=31777 ORDER BY seq""").fetchall():
    print(dict(q))
con.close()
