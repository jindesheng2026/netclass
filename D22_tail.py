# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,answer,analysis,has_answer FROM questions WHERE txt_reason LIKE '%答案字段是解析%' ORDER BY id""").fetchall()
IMG=re.compile(r'【IMG:[^】]+】')
TAIL=re.compile(r'(答[:：]|故答案为|故填|故选|答案为)[^\n。；;]*([A-DＡ-Ｄ√×对错是否]|-?\d+(?:\.\d+)?(?:/\d+)?|[一-龥]{1,6})\s*[。；;]?$')
def form(a):
    a=(a or '').strip()
    if not a: return 'EMPTY'
    rest=IMG.sub('',a).strip()
    if rest=='': return 'IMGONLY'
    if re.match(r'^(解[:：]|分析[:：]|解答[:：]|【解答】|【分析】|【详解】|【解析】|答[:：])',a): return 'PARSE'
    if re.match(r'^【第\d+空】',a): return 'BLANK'
    if re.match(r'^[A-DＡ-Ｄ√×对错是否错对0-9０-９\s\.\,\:：/\-x×÷%()（）≤≥<>≈°]+$',a): return 'VALUE'
    return 'OTHER'
tailhit=[]
for r in rows:
    c=form(r[4])
    if c=='PARSE' and TAIL.search(r[4] or ''):
        tailhit.append(r)
print("PARSE 尾部带结论值",len(tailhit))
for r in tailhit:
    print("="*60,f"#{r[0]} {r[2]} ans={r[4]!r}")
db.close()
