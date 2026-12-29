import sqlite3,json,csv,os,datetime
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
old=cur.execute("select stem,options,analysis from questions where id=1958379").fetchone()
stem='如图，观察图象，可以得出不等式组 ｛ 3x + 1 > 0，0.5x − 1 < 0 的解集是（　）【IMG:p738189_p1_1.png】'
opts=json.dumps(["x < −1/3","−1/3 < x < 0","x > 2","−1/3 < x < 2"],ensure_ascii=False)
ana=('解不等式 3x + 1 > 0，得 x > −1/3；\n'
     '解不等式 0.5x − 1 < 0，得 x < 2．\n'
     '两个解集取公共部分，得 −1/3 < x < 2，故选 D．\n'
     '（图象为直线 y = 3x + 1 与 y = 0.5x − 1，前者的零点在 −1/3，后者的零点在 2。）')
cur.execute("update questions set stem=?, options=?, analysis=?, cond_bad=0, cond_reason=NULL, pickable=1 where id=?",(stem,opts,ana,1958379))
c.commit()
r=cur.execute("select stem,options,answer,analysis,pickable,cond_bad from questions where id=1958379").fetchone()
print('新题干:',r[0]); print('新选项:',r[1]); print('答案:',r[2]); print('pickable',r[4],'cond_bad',r[5])
p=r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
new=not os.path.exists(p)
with open(p,'a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    if new: w.writerow(['时间','题id','卷id','类型','原题干','原选项','原答案','新题干','新答案','说明'])
    w.writerow([datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),1958379,738189,'题干缺失（不等式组丢一条）',old[0],old[1],'D',stem,'D','原卷23.3第5题：不等式组 3x+1>0 与 0.5x-1<0；库内只剩 0.5x-1<0，前半条被 ⁰ 吃掉；选项分式塌陷与页码污染一并重建'])
print('已留痕')
