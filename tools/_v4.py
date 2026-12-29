import sqlite3, re, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
old=cur.execute('select stem from questions where id=1288627').fetchone()[0]
new=old.replace('每棵产量的平均数 x （单位：千克）\n及方差（单位：千克2）如下表所示',
 '每棵产量的平均数（单位：千克）及方差（单位：千克²）如下：')
new=re.sub(r'甲 乙 丙\s*\nx 44 44 42\s*\nS2 1\.7 1\.5 1\.7\s*$',
 '甲：平均数 44、方差 1.7；乙：平均数 44、方差 1.5；丙：平均数 42、方差 1.7．', new)
print('改前:',repr(old[-90:]))
print('改后:',repr(new[-120:]))
if new!=old:
    cur.execute('update questions set stem=? where id=1288627',(new,)); c.commit()
    with open(r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
        csv.writer(f).writerow([1288627,'stem',old,new,'空格排版表格在网页折叠成一行，改为线性描述'])
    print('已写库')
# 同类统计：题干含「下表/表格」且出现空格对齐多行数字
TAB=re.compile(r'(甲|姓|组|项目|类别|选项|年份|次数|成绩|成绩|班级|学生)\s+\S+\s+\S+')
n=0; rows=[]
for qid,stem in cur.execute("select id,stem from questions where pickable=1 and (stem like '%如下表%' or stem like '%下表%' or stem like '%表格%')"):
    s=stem or ''
    lines=[l for l in s.split('\n') if l.strip()]
    spacey=sum(1 for l in lines if len(re.findall(r'(?:\S+\s{1,}){2,}\S+', l))>0 and re.search(r'\d', l))
    if spacey>=2:
        n+=1
        if len(rows)<3000: rows.append((qid,s[:120]))
print('疑似空格表格题', n)
for r in rows[:4]: print(' ',r[0],repr(r[1][:100]))
with open(r'E:\jin\netclass\data\export\题干表格错位_待处理_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','题干前120']); w.writerows(rows)
print('csv', len(rows))
