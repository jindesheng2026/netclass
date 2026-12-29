# -*- coding: utf-8 -*-
r"""stage_summary.py —— 汇总本轮处置"""
import csv, os

OUT = r'E:\jin\netclass\data\export\题库治理汇总_20261205.csv'
E = r'E:\jin\netclass\data\export'
rows = [
    ['体检基线', '可出卷题 774,667 / 命中 40,429（5.2%）', 'tools\\health_scan4.py', '题目体检_20261205.csv'],
    ['纯答案卷整卷入闸', '11 卷 / 430 题', 'tools\\stage1_apply.py', '纯答案卷处置_20261205.csv'],
    ['零散解题过程当题干剔除', '1,092 题 / 497 卷', 'tools\\stage1_apply.py', '纯答案卷处置_20261205.csv'],
    ['「故选X」补答案', '2,983 题（拒收 309）', 'tools\\stage3_pick_ans.py', '故选补答案_20261205.csv'],
    ['选项区切分错乱剔除', '3,333 题 / 2,386 卷', 'tools\\stage2_apply.py', '选项异常剔除_20261205.csv'],
    ['选项重复/题干过短/答案越界剔除', '54 题', 'tools\\stage5_misc.py', '零星剔除_20261205.csv'],
    ['证明过程当题干剔除', '51 题', 'tools\\stage6_apply.py', '证明题干剔除_20261205.csv'],
    ['终态', '可出卷题 771,280 / 命中 36,932（4.8%）', 'tools\\health_scan4.py', '题目体检_20261205.csv'],
    ['— 未处置 —', '', '', ''],
    ['解析题号不符（题组解析合并）', '1,020 题 / 445 卷', '留待整卷视觉重解析', ''],
    ['答案空但解析有', '35,983 题 / 9,829 卷（70% 解析本身无答案，答案在公式图里）', '留待视觉重解析或弃用', ''],
]
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['动作', '数量', '脚本/说明', '明细清单'])
    w.writerows(rows)
print('汇总:', OUT)
for name in ['题目体检_20261205.csv', '纯答案卷处置_20261205.csv', '故选补答案_20261205.csv',
             '选项异常剔除_20261205.csv', '零星剔除_20261205.csv', '证明题干剔除_20261205.csv']:
    p = os.path.join(E, name)
    print('  %-28s %s' % (name, '存在' if os.path.exists(p) else '缺失'))
