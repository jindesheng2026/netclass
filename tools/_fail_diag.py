# -*- coding: utf-8 -*-
"""32 卷 failed 诊断：原文到底有多少题、有没有答案，先看再动"""
import os, re, sys, sqlite3, json
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import parser as P
import db

conn = sqlite3.connect(r"data/app.db")
conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT * FROM resources WHERE parse_status='failed' ORDER BY id").fetchall()
out = []
for r in rows:
    rd = dict(r)
    try:
        status, qs, msg, quality = P.parse_resource(rd)
        n = len(qs); na = sum(1 for q in qs if q.get('has_answer') or q.get('answer'))
        out.append((rd['id'], rd['subject'], rd['ext'], rd['text_len'], status, n, na, msg[:60]))
    except Exception as e:
        out.append((rd['id'], rd['subject'], rd['ext'], rd['text_len'], 'EXC', 0, 0, str(e)[:60]))

print("%-7s %-4s %-5s %-7s %-9s %4s %4s %s" % ("卷", "科", "格式", "文本长", "状态", "题", "答", "msg"))
for o in out:
    print("%-7s %-4s %-5s %-7s %-9s %4d %4d %s" % (o[0], o[1] or "", o[2], o[3], o[4], o[5], o[6], o[7]))
tot_q = sum(o[5] for o in out); tot_a = sum(o[6] for o in out)
print("合计 题 %d 带答 %d ; 有答卷 %d" % (tot_q, tot_a, sum(1 for o in out if o[6] > 0)))
