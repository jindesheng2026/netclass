import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
n=cur.execute("select count(*) from questions where resource_id=737543").fetchone()[0]
cur.execute("""update questions set cond_bad=1, cond_reason='卷737543：公式字母抽成替换符(FFFD 8.2%)，题干缺条件', pickable=0 where resource_id=737543""")
c.commit()
with open(r'E:\jin\netclass\data\export\整卷出池_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    csv.writer(f).writerow([737543,'【人教】8上数学第3次月考02【第13-17章】.pdf',n,'FFFD 8.17%，题干中△ABC/DE 等字母全部丢失'])
print('737543 出池', n)
