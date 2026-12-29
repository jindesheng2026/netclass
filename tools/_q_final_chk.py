# -*- coding: utf-8 -*-
import sqlite3, csv, os
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
print('== 三题现状 ==')
for qid in (2144691, 2123359, 1845160):
    r = c.execute('SELECT id,qtype,answer,analysis,stem FROM questions WHERE id=?', (qid,)).fetchone()
    if not r:
        print('#%d 不存在' % qid); continue
    print('#%d %s ans=[%s] 解析%d字 题干%d字' % (qid, r['qtype'], (r['answer'] or '')[:36],
                                          len(r['analysis'] or ''), len(r['stem'] or '')))
print('\n== 本轮修复量 ==')
print('R3 qtype→solve: %d 题' % c.execute('SELECT COUNT(*) FROM _qtype_bak_20261210').fetchone()[0])
print('R4 解析去重:    %d 题' % c.execute('SELECT COUNT(*) FROM _anadedup_bak_20261210').fetchone()[0])
print('全库题量:       %d' % c.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
print('有答案:         %d' % c.execute('SELECT COUNT(*) FROM questions WHERE has_answer=1').fetchone()[0])
out = r'E:\jin\netclass\data\export\D17_三题诊断与同类清理_20261210.csv'
rows = [('题号', '卷', '错误类型', '症状', '处置'),
        ('2144691', '广东省深圳外国语学校2022-2023七上期末（解析版）', '上标丢失', '题干 − anb3 / −2a2bm−2，指数 n、3、2、m−2 未上标；答案 3 正确', '留待抽取层（span 字号判上下标）'),
        ('2123359', '专题01 识别三线八角（解析版）', '解析重复', '末句「根据内错角…得出即可」出现两次', '已修：164→146 字'),
        ('1845160', '1.6.1 有理数的加法法则（分层练习）', '分数丢失+答案混解析', '题干「-2， -2 ，0」后挂 1 1 1 1 1 1 碎片；answer 塞整段推理', '留待抽取层；字段不可复原'),
        ('同类', 'fill/choice 答案混解析', '答案混解析', '2,214 题 / 1,394 卷，多为小学应用题被误判 fill', '部分已修：39 题 qtype→solve'),
        ('同类', '题干「1 1 1」碎片', '上标/分数丢失', '严格 1,013 题；含片段 2,911 题', '待抽取层'),
        ('同类', '解析句级重复', '解析重复', '46,987 题（11.5% 全库）', '已修，备份 _anadedup_bak_20261210')]
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    csv.writer(fh).writerows(rows)
print('\n-> %s' % out)
