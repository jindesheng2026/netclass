# -*- coding: utf-8 -*-
"""汇总七/八/九扫描结果：在池分桶聚合 + 统一回源明细清单。不改库。"""
import sqlite3, os, csv, re, datetime, collections
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
EXP=os.path.join(ROOT,'data','export'); TODAY=datetime.date.today().strftime('%Y%m%d')
GT={'七':'G7','八':'G8','九':'G9'}
# 本轮已写库 ts（P1 + P2a 七年级）
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
written={r['id'] for r in con.execute("SELECT DISTINCT id FROM _r99_bak WHERE ts IN ('20261216_204555','20261216_204648','20261216_211527','20261216_211608')")}
print('本轮已写库',len(written))

ADVICE={
 'B01_空题干':'核图：公式图承载则保留，真空题评估出池',
 'B02_答案等于题干':'出池（答案误抓题干）',
 'B03_题干混入答案区':'回源剥离答案段',
 'B04_题干水印广告':'回源剥离引流（规则未剥净者人工）',
 'B04b_解析引流尾行':'回源剥尾行引流；双段错配转人工',
 'B05_页脚卷名':'回源剥页脚/卷名行',
 'B06_乱码残文':'回源按页图还原；大括号族评估整卷重解析',
 'B07_选项不足或空':'回源补选项或出池',
 'B08_选项重复':'回源核对选项（分数散落+串解析残文）',
 'B09_选项内嵌字母':'豁免：库口径规范写法，不改',
 'B10_答案超选项':'回源核对答案与选项数',
 'B11_选择题答案非字母':'回源核对答案',
 'B12_题干只剩选项':'出池',
 'B13_题干串下一大题':'人工回源剥栏目/卷名串入',
 'B14_IMG标记断头':'核图：有效公式图保留，空引用去错挂',
 'B15_解析句级重复':'人工核：错配/双遍/正常点评分类处理',
 'B16_答案整图':'回源补文字结论或保留图答案',
 'B17_无答案但解析有结论':'版本属性：不据此批量补答案',
 'B18_题干元信息残题':'出池',
 'B19_纯数字乱码':'出池',
 'B20_悬空结尾':'回源补全题干',
 'B21_答案为标签无结论':'回源从解析回填结论',
}
agg=collections.defaultdict(lambda: collections.Counter())  # grade -> bucket -> 在池数
detail_rows=[]
grade_pool={}; grade_total={}
for grade,g in GT.items():
    det=os.path.join(EXP,f'_r105_{g}病害明细_{TODAY}.csv')
    pool=set(); tot=set()
    for r in csv.DictReader(open(det,encoding='utf-8-sig')):
        qid=int(r['题目id']); tot.add(qid)
        if r['在池']!='是': continue
        pool.add(qid)
        agg[grade][r['桶码']]+=1
        if qid not in written:
            detail_rows.append([grade,qid,r['资源id'],r['seq'],r['题型'],r['桶码'],r['动作'],ADVICE.get(r['桶码'],''),r['题干摘要']])
    grade_pool[grade]=len(pool); grade_total[grade]=len(tot)
    print(grade,'命中',len(tot),'在池',len(pool))

# 汇总 CSV
summ=os.path.join(EXP,f'_r105_七九九病害汇总_{TODAY}.csv')
with open(summ,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['年级','桶码','名称','动作','在池题数','处置建议'])
    names={}
    for grade in GT:
        det=os.path.join(EXP,f'_r105_{GT[grade]}病害汇总_{TODAY}.csv')
        for r in csv.DictReader(open(det,encoding='utf-8-sig')):
            names[r['桶码']]=(r['名称'],r['动作'])
    for grade in GT:
        for b,n in sorted(agg[grade].items()):
            nm,act=names.get(b,('',''))
            w.writerow([grade,b,nm,act,n,ADVICE.get(b,'')])
# 回源明细
detout=os.path.join(EXP,f'_r105_七九九回源明细_{TODAY}.csv')
with open(detout,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['年级','题目id','资源id','seq','题型','桶码','动作','处置建议','题干摘要'])
    w.writerows(sorted(detail_rows,key=lambda x:(x[0],x[1])))
print('\n汇总',summ)
print('回源明细',detout,'行数',len(detail_rows))
# 各年级在池合计
for grade in GT:
    print(grade,'在池病害合计',sum(agg[grade].values()))
con.close()
