# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE txt_reason LIKE '%答案字段是解析%' ORDER BY id""").fetchall()
IMG=re.compile(r'【IMG:[^】]+】')
def form(a):
    a=(a or '').strip()
    if not a: return 'EMPTY'
    rest=IMG.sub('',a).strip()
    if rest=='': return 'IMG'
    if re.match(r'^(解[:：]|分析[:：]|解答[:：]|【解答】|【分析】|【详解】|【解析】|答[:：])',a): return 'PARSE'
    if re.match(r'^【第\d+空】',a): return 'BLANK'
    if re.match(r'^[A-DＡ-Ｄ√×对错是否错对0-9０-９\s\.\,\:：/\-x×÷%()（）≤≥<>≈°]+$',a): return 'VALUE'
    return 'OTHER'
for r in rows:
    if form(r[4])=='OTHER':
        print("="*70)
        print(f"#{r[0]} {r[2]} ans={r[4]!r}")
        print(" STEM:",(r[3] or '')[:70])
db.close()
