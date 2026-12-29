# -*- coding: utf-8 -*-
import sys, re, csv, datetime
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
def clean(s): return re.sub(u'[\ud800-\udfff]','',s or '')
EDITS=[
 (1883521,'stem','方程 2/(x−3)=3/x 的解是______．','题干分式拆行，按原卷 p3 第14题重建：2/(x−3)=3/x'),
 (1748233,'stem','（金台区校级月考）把一个正方体纸盒展成一个平面图形，至少需要剪开______条棱．','题干写着答案「7」，改为填空位'),
 (1697080,'answer','√3；2+√7','答案只剩「；2+ ．」，按解析补：最小 √3、最大 2+√7'),
 (1741822,'stem','（滨湖区期末）设两直角边分别为3、4的直角三角形的外接圆和内切圆的半径长分别为R和r，则R﹣r＝______．','题干写着答案「1.5」，改为填空位'),
 (1889656,'stem','（2024·绥化市·中考真题）计算：(𝑥−𝑦)/𝑥 ÷ (𝑥²−2𝑥𝑦+𝑦²)/𝑥 = ______．','题干分式竖排错乱，按原卷 p12 第12题重建'),
 (1889656,'answer','1/(𝑥−𝑦)','答案只剩分母 𝑥−𝑦，补回 1/(x−y)'),
]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _q5_bak as select * from questions where 0")
    for qid in sorted(set(x[0] for x in EDITS)):
        st,op,an,al=c.execute("select stem,options,answer,analysis from questions where id=?",[qid]).fetchone()
        print('='*20,'q%d 现状'%qid)
        print(' STEM:',(st or '')[:120].replace('\n','|'))
        print(' ANS :',repr(an))
    print()
    print('=== 写库 ===')
    before=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    bk=[]
    for qid,fld,new,why in EDITS:
        if qid not in bk:
            c.execute("insert into _q5_bak select * from questions where id=?",[qid]); bk.append(qid)
        c.execute("update questions set %s=? where id=?"%fld,[new,qid])
        print(' q%d set %s = %r'%(qid,fld,new[:70]))
    after=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('池量',before,'->',after)
    # 复核
    for qid in sorted(set(x[0] for x in EDITS)):
        st,op,an=c.execute("select stem,answer from questions where id=?",[qid]).fetchone()
        print(' 复核 q%d STEM=%s | ANS=%r'%(qid,(st or '')[:90].replace('\n','|'),an))
p=r'E:\jin\netclass\data\export\解析错误5题_修复_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','字段','改后','原因']); w.writerows([[a,b,clean(cc),clean(d)] for a,b,cc,d in EDITS])
print('台账',p,len(EDITS))
