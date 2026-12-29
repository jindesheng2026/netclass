import sqlite3,json,csv,os,datetime
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
old=cur.execute("select options from questions where id=1965421").fetchone()
opts=json.dumps(["³√8","√(−2²)","√5","√a"],ensure_ascii=False)
cur.execute("update questions set options=?, cond_bad=0, cond_reason=NULL, pickable=1 where id=1965421",(opts,))
c.commit()
print('新选项',cur.execute("select options from questions where id=1965421").fetchone()[0])
p=r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
with open(p,'a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow([datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),1965421,738486,'选项根号丢失（题干本身完整）','下列式子中一定是二次根式的是（）',old[0],'C','下列式子中一定是二次根式的是（）',json.dumps(["³√8","√(−2²)","√5","√a"],ensure_ascii=False),'C','原卷第1题选项为 ∛8 / √(−2²) / √5 / √a，文本层根号全丢成 3 8 / -22 / 5 / a；该卷 13 页整卷根号均为矢量绘制'])
print('已留痕')
