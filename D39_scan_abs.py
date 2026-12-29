# -*- coding: utf-8 -*-
"""D39 同类扫描: 绝对值竖线丢失族。
信号: 题干把 |a|=2 拍成 a=2(无竖线、无±), 解析却出现 a=±2 / b=±7。
粗筛: 解析含 '±', 题干不含 '±' 也不含 '|'; 提取题干字母=正数对, 看解析是否 ± 该字母。"""
import os, sys, sqlite3, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
rows=con.execute("SELECT id,resource_id,stem,analysis,answer FROM questions WHERE analysis LIKE '%±%'").fetchall()
print('解析含± 总数',len(rows))
out=[]
for r in rows:
    stem=r['stem'] or ''; ana=r['analysis'] or ''
    if r['id'] in EX: continue
    if '±' in stem: continue
    if '|' in stem: continue
    # 解析里 ± 前缀字母, 如 a=±2, b=±7, a = ±2
    pm=re.findall(r'([a-zA-Z])\s*=\s*±\s*\d+', ana)
    if not pm: continue
    # 题干该字母是否被写成 = 正数(无竖线)
    for L in set(pm):
        m=re.search(r'\b%s\s*=\s*(\d+)'%L, stem)
        if m:
            out.append((r['id'],r['resource_id'],L,m.group(1),stem[:70].replace('\n',' '),ana[:120].replace('\n',' ')))
            break
print('竖线丢失候选',len(out))
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D39_abs_lost.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','letter','val','stem','ana'])
    w.writerows(out)
con.close()
