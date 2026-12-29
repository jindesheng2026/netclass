# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer,txt_reason FROM questions WHERE txt_reason LIKE '%答案字段是解析%' ORDER BY id""").fetchall()
IMG=re.compile(r'【IMG:[^】]+】')
def form(a):
    a=(a or '').strip()
    if not a: return 'EMPTY_空'
    rest=IMG.sub('',a).strip()
    if rest=='': return 'IMGONLY_答案图'
    if re.match(r'^(解[:：]|分析[:：]|解答[:：]|【解答】|【分析】|【详解】|【解析】|答[:：])',a): return 'PARSE_解析句串入'
    if re.match(r'^【第\d+空】',a): return 'BLANK_第N空格式'
    if re.match(r'^[A-DＡ-Ｄ√×对错是否错对0-9０-９\s\.\,\:：/\-x×÷%()（）≤≥<>≈°]+$',a): return 'VALUE_纯答案值'
    return 'OTHER_待核'
for r in rows:
    c=form(r[5])
    if c in ('VALUE_纯答案值','BLANK_第N空格式','IMGONLY_答案图'):
        print("="*70)
        print(f"#{r[0]} rid={r[1]} {r[2]} [{c}] ans={r[5]!r}")
        print(" STEM:",r[3])
        print(" ANA:",(r[6] or '')[:120].replace('\n','|'))
db.close()
