# -*- coding: utf-8 -*-
import os, sys, csv, sqlite3, re, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
plan=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_drift_plan.csv'),encoding='utf-8-sig')))[1:]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
# 选 PDF 卷抽查 6 个
pdfs=[p for p in plan if p[5].lower().endswith('.pdf')][:6]
def words(t): return set(re.findall(r'[0-9A-Za-z\u4e00-\u9fff]{3,}',t or ''))
for p in pdfs:
    rid=p[1]; new=p[5]
    qs=con.execute("SELECT id,stem,analysis FROM questions WHERE resource_id=? ORDER BY seq LIMIT 3",(rid,)).fetchall()
    try:
        doc=fitz.open(new); txt=''.join(pg.get_text() for pg in doc); doc.close()
    except Exception as e:
        print('rid%s 打开失败 %s'%(rid,e)); continue
    tw=words(txt)
    print('\nrid%s 库内题%s 副本页数文本字数%d'%(rid,p[2],len(txt)))
    for q in qs:
        qw=words(q['stem'])
        hit=len(qw & tw)
        print('  #%s 题干词%d 副本命中%d | %s'%(q['id'],len(qw),hit,(q['stem'] or '')[:34]))
con.close()
