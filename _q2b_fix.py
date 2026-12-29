# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
S1='（长春期末）在△ABC中，∠C＝90°，AB＝4，BC＝3，则边AC的长为______．'
S2='在△ABC和△A′B′C′中，AB/AC = A′B′/A′C′．要使△ABC∽△A′B′C′，还需添加一个条件，那么这个条件可以是______（写出一种情况即可）．'
A2='∠A = ∠A′（答案不唯一）'
N2='''已知两边对应成比例，结合相似三角形的判定规则添加条件即可．
解：已知 AB/AC = A′B′/A′C′，
若添加条件∠A = ∠A′，则满足“两边成比例且夹角相等”，
可判定△ABC∽△A′B′C′．
故答案为：∠A = ∠A′．
本题考查了相似三角形的判定，掌握两边成比例且夹角相等的两个三角形相似是解题的关键．'''
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _q2b_bak as select * from questions where 0")
    c.execute("delete from _q2b_bak")
    c.execute("insert into _q2b_bak select * from questions where id in (1753870,1925128)")
    c.execute("update questions set stem=? where id=1753870",[S1])
    c.execute("update questions set stem=?,answer=?,analysis=? where id=1925128",[S2,A2,N2])
    c.commit()
    for qid in (1753870,1925128):
        s,a,l=c.execute("select stem,answer,analysis from questions where id=?",[qid]).fetchone()
        print('###',qid); print('STEM:',s); print('ANS:',a); print('ANL:',l[:90].replace('\n','|'),'…')
    print('备份:',c.execute("select count(*) from _q2b_bak").fetchone()[0])
rows=[(1753870,'stem','题干尾部删掉混入的答案「√(7)」，改为填空位'),
      (1925128,'stem','符号乱码重建：V→△、Ð→∠、¢→′；AB/AC、A′B′/A′C′ 分式拼回；补填空位'),
      (1925128,'answer','抽样→规范：∠A = ∠A′（原 ÐA = ÐA¢）'),
      (1925128,'analysis','整段重建：符号归位、分式拼回、删掉下一题节标题「题型六 …」')]
p=r'E:\jin\netclass\data\export\1753870_1925128_修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','字段','改动']); w.writerows(rows)
print('台账',len(rows))
