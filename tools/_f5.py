import sqlite3,re,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("select id,resource_id,stem from questions where pickable=1 and coalesce(cond_bad,0)=0").fetchall()
print('池内题',len(rows))
tests={
 'A 运算符后接分号': re.compile(r'[+\-−×÷]\s*[；;]'),
 'B 等号后接分号/逗号': re.compile(r'=\s*[，,；;](?!\s*\d)'),
 'C 运算符后接句号': re.compile(r'[+\-−×÷]\s*[．。]'),
}
for name,pat in tests.items():
    hit=[(qid,rid,s) for qid,rid,s in rows if s and pat.search(s)]
    print('%s: 题 %d 卷 %d'%(name,len(hit),len(set(x[1] for x in hit))))
    for x in hit[:3]: print('     ',x[0],repr(x[2][:60]))
# 组合：A 或 B，且含 x
A=tests['A 运算符后接分号']; B=tests['B 等号后接分号/逗号']
comb=[(qid,rid,s) for qid,rid,s in rows if s and (A.search(s) or B.search(s)) and ('x' in s or 'X' in s)]
print('A∪B 且含 x：题 %d 卷 %d'%(len(comb),len(set(x[1] for x in comb))))
for x in comb[:5]: print('     ',x[0],repr(x[2][:70]))
