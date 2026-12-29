import sqlite3,csv,os,datetime
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
old=cur.execute("select stem,answer,analysis,qtype from questions where id=1961555").fetchone()
stem=('已知 A = (2^x − 1)/(2^x + 1)，B = (2^(−x) − 1)/(2^(−x) + 1)，x 为整数，求证：A = −B．')
ana=('方法一：把 B 的分子分母同乘 2^x：\n'
     'B = (2^(−x) − 1)/(2^(−x) + 1) = (1 − 2^x)/(1 + 2^x) = −(2^x − 1)/(2^x + 1) = −A．\n'
     '方法二：通分证 A + B = 0：\n'
     'A + B = [(2^x − 1)(2^(−x) + 1) + (2^(−x) − 1)(2^x + 1)] / [(2^x + 1)(2^(−x) + 1)]，\n'
     '分子 = (2^x − 2^(−x)) + (2^(−x) − 2^x) = 0，\n'
     '∴ A + B = 0，即 A = −B．')
cur.execute("update questions set stem=?, answer=?, analysis=?, qtype='solve', has_answer=1, cond_bad=0, cond_reason=NULL where id=1961555",(stem,'见证明过程（A = −B）',ana))
c.commit()
print('已更新'); 
r=cur.execute("select stem,answer,length(analysis),qtype,pickable from questions where id=1961555").fetchone()
for x in r: print(' ',repr(x)[:160])
p=r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
with open(p,'a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow([datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),1961555,738324,'题干缺失+答案解析错挂',old[0],'[]',old[1][:60],stem,'见证明过程（A = −B）','原卷第10题：A=(2^x−1)/(2^x+1)，B=(2^(−x)−1)/(2^(−x)+1)，证 A=−B；库内题干塌成「已 知 A= 2 1 ，−B= 2 1」，答案栏是别题的 π，解析串了第1-4题'])
print('已留痕')
