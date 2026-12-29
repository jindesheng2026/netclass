# -*- coding: utf-8 -*-
"""1) 输出两轮抽检判定 CSV；2) 扫描题干里的讲义结构污染文本"""
import sqlite3, csv
DB = r'E:\jin\netclass\data\app.db'
OUT = 'E:\\jin\\netclass\\data\\export\\'

V1 = {
 '勾股定理': '对,对,存,对,错,对,错,对,对,错,对,对,对,对,对,对,对,对,对,对',
 '全等三角形的性质': '对,对,对,错,存,对,存,对,对,错,对,对,对,对,错,对,对,对,错,对',
 '二次函数的图象与开口方向': '错,对,对,对,对,对,对,对,对,对,对,对,对,对,对,对,对,对,对,对',
 '一次函数的图象与性质': '对,对,对,错,对,对,对,对,对,对,对,对,对,对,对,对,存,对,对,存',
 '圆的有关性质': '对,对,错,错,错,对,错,对,错,错,错,错,对,错,错,对,错,错,错,错',
}
for k in list(V1):
    V1[k] = V1[k].split(',')

R1 = {
 (1, 2): '借“勾股方程/勾股函数”命名，实考一元二次方程根与系数',
 (1, 4): '题干混入解题技巧文本，实为三角函数计算',
 (1, 6): '讲义方法文本残片，不是题目',
 (1, 10): '自定义“勾股值”(|x|+|y|)，实为坐标系面积题',
 (2, 4): '特殊平行四边形（正方形判定），非全等性质',
 (2, 5): '题干残缺（“AB上一动点”起头），无法判定',
 (2, 7): '题干截断，考点疑为角关系/全等',
 (2, 10): '二次函数存在性问题',
 (2, 15): '相似三角形，非全等',
 (2, 19): '教材目录残片，不是题目',
 (3, 1): '无人机轨迹属二次函数应用(22.3)，非图象与开口方向',
 (4, 4): 'y=|x-1|+a 是绝对值函数，不是一次函数',
 (4, 17): '行程问题属19.3应用，仅借图象',
 (4, 20): '19.3 实际问题与一次函数',
 (5, 3): '扇形面积属24.4，非24.1性质',
 (5, 20): '旋转+阴影面积，非圆的性质',
}
for i in [4, 5, 7, 9, 10, 11, 12, 14, 15, 17, 18, 19]:
    R1[(5, i)] = '统计图表题，“圆心角”指扇形统计图圆心角，非圆的性质'

V2 = {'圆的有关性质': '对,对,对,对,对,对,对,错,对,对,对,对,对,对,对,对,对,对,对,对',
      '全等三角形的性质': '对,对,错,对,错,对,对,对,对,对,错,对,对,对,对,对,存,对,对,对',
      '勾股定理': '对,对,对,对,对,对,错,错,对,对,对,错,错,对,对,对,对,对,存,对'}
for k in list(V2):
    V2[k] = V2[k].split(',')

R2 = {
 ('圆的有关性质', 8): '手拉手模型（等腰/全等），非圆',
 ('全等三角形的性质', 3): '中心对称命题，非全等性质',
 ('全等三角形的性质', 5): '中心对称/全等形命题，属中心对称',
 ('全等三角形的性质', 11): '二次函数与几何动点',
 ('全等三角形的性质', 17): '四边形模型题，题干未见全等，存疑',
 ('勾股定理', 7): '函数 y=6/|x|-|x| 图象探究',
 ('勾股定理', 8): '“第1~2章（勾股定理+实数）”目录残片',
 ('勾股定理', 12): '等腰三角形旋转，属特殊三角形',
 ('勾股定理', 13): '中心对称与平行四边形',
 ('勾股定理', 19): '“勾系一元二次方程”借名考方程，存疑',
}

rows = []
with open(OUT + '_kp_sample_raw.csv', encoding='utf-8-sig') as f:
    for r in list(csv.reader(f))[1:]:
        if len(r) < 6:
            continue
        kp, idx = r[0], int(r[1])
        rows.append([kp, idx, r[2], r[3], V1[kp][idx - 1], '', r[5]])
with open(OUT + '知识点关键词抽检_判定明细_20261205.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['知识点', '序号', '题id', '题型', '判定', '理由', '卷名'])
    w.writerows(rows)

rows2 = []
with open(OUT + '_kp_sample_after_qd.csv', encoding='utf-8-sig') as f:
    for r in list(csv.reader(f)):
        if len(r) < 6:
            continue
        kp, idx = r[0], int(r[1])
        rows2.append([kp, idx, r[2], r[3], V2[kp][idx - 1], R2.get((kp, idx), ''), r[5]])
with open(OUT + '知识点关键词抽检_改词后复检_20261205.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['知识点', '序号', '题id', '题型', '判定', '理由', '卷名'])
    w.writerows(rows2)

for kp, v in V1.items():
    print(kp, '首轮 对%d 错%d 存疑%d 准确率%.0f%%' % (v.count('对'), v.count('错'), v.count('存'), v.count('对') * 5))
for kp, v in V2.items():
    print(kp, '改词后 对%d 错%d 存疑%d 准确率%.0f%%' % (v.count('对'), v.count('错'), v.count('存'), v.count('对') * 5))

c = sqlite3.connect(DB, timeout=90)
c.text_factory = str
cur = c.cursor()
tot = cur.execute("select count(*) from questions where pickable=1").fetchone()[0]
print('池内题', tot)
for p in ['题型', '易错点', '重难点', '解题技巧', '方法点拨', '思路点拨', '考点训练', '分层练习']:
    n = cur.execute("select count(*) from questions where pickable=1 and stem like ?", ('%' + p + '%',)).fetchone()[0]
    print(p, n, '%.1f%%' % (n * 100.0 / tot))
n2 = cur.execute("""select count(*) from questions where pickable=1 and (stem like '%题型%' or stem like '%易错点%'
 or stem like '%重难点%' or stem like '%解题技巧%' or stem like '%方法点拨%' or stem like '%思路点拨%'
 or stem like '%考点训练%' or stem like '%分层练习%')""").fetchone()[0]
print('至少含一项', n2, '%.2f%%' % (n2 * 100.0 / tot))
