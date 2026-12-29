# -*- coding: utf-8 -*-
import sqlite3, io, csv, os
DB=r'E:\jin\netclass\data\app.db'
c=sqlite3.connect(DB,timeout=180); c.text_factory=str; cur=c.cursor()
new_stem = ("已知：如图，AB = AC，BD = CD，DE ⊥ AB 于点 E，DF ⊥ AC 于点 F，点 E、F 分别为垂足．\n"
            "（1）证明：DE = DF；\n"
            "（2）试说明 AD 平分 ∠BAC；\n"
            "（3）连结 EF，证明：AD 垂直平分线段 EF．\n"
            "【IMG:p737858_p5_1.png】")
new_ans = "(1) DE = DF（证明见解析） (2) AD 平分 ∠BAC (3) AD 垂直平分 EF（证明见解析）"
new_ana = ("（1）连结 AD．在△ABD 和△ACD 中，AB = AC，BD = CD，AD = AD，\n"
           "∴ △ABD ≌ △ACD（SSS），∴ ∠BAD = ∠CAD．\n"
           "∵ DE ⊥ AB，DF ⊥ AC，∴ ∠AED = ∠AFD = 90°，\n"
           "在 Rt△ADE 和 Rt△ADF 中，∠EAD = ∠FAD，AD = AD，\n"
           "∴ Rt△ADE ≌ Rt△ADF（AAS），∴ DE = DF．\n"
           "（2）由（1）∠BAD = ∠CAD，即 AD 平分 ∠BAC；\n"
           "（也可直接用角平分线的性质：到角两边距离相等的点在角的平分线上．）\n"
           "（3）由 Rt△ADE ≌ Rt△ADF 得 AE = AF，又 DE = DF，\n"
           "∴ 点 A、D 都在线段 EF 的垂直平分线上，∴ AD 垂直平分线段 EF．")
cur.execute("update questions set stem=?,answer=?,analysis=?,cond_bad=0,cond_reason=NULL,pickable=1 where id=1950306",
            (new_stem,new_ans,new_ana))
print('更新',cur.rowcount,'题')
c.commit()
r=cur.execute("select id,length(stem),pickable,cond_bad,cond_reason from questions where id=1950306").fetchone()
print('复核',r)
# 留痕
p=r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
exists=os.path.exists(p)
with io.open(p,'a',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    if not exists: w.writerow(['题id','卷id','问题','处置','时间'])
    w.writerow([1950306,737858,'FFFD 字母层丢失，题干只剩符号（原判整卷出池）','据配图 p737858_p5_1.png 重建题干/答案/解析，单题放回池','2026-12-05'])
print('留痕',p)
# 同类扫描：FFFD 卷里有配图的题
q=cur.execute("""select count(distinct q.resource_id), count(*) from questions q join resources r on r.id=q.resource_id
   where coalesce(q.cond_reason,'') like '%FFFD%' and coalesce(q.images,'')<>''""").fetchone()
print('FFFD 出池且带配图的题：卷 %s / 题 %s'%(q[0],q[1]))
q2=cur.execute("select count(distinct resource_id),count(*) from questions where coalesce(cond_reason,'') like '%FFFD%'").fetchone()
print('FFFD 出池全部：卷 %s / 题 %s'%(q2[0],q2[1]))
