# -*- coding: utf-8 -*-
"""全库扫描：识别被当成试卷解析进来的「教辅类」资料（练习册/讲义/知识清单/教辅整书/答案册等）。

  python tools/scan_jiaofu.py            # 预览统计
  python tools/scan_jiaofu.py --run      # 标为教辅：category='教辅'、internal_only=1、questions.pickable=0
"""
import os, re, csv, sys, sqlite3, collections

ROOT = r'E:\jin\netclass'
os.chdir(ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')

# 强特征：命中即判定为非试卷（教辅/讲义/素材）
RULES = [
    ('知识清单', r'知识点(总结|归纳|梳理|清单|汇总|大全|填空|默写)|知识清单|知识梳理|知识汇总|知识归纳'),
    ('考点总结', r'(考点|考纲|重点|难点|高频|必考)(总结|归纳|梳理|清单|汇总|必背|速记|突破表|一览)'),
    ('讲义学案', r'讲义|学案|导学案|导学稿|教案|说课|教学设计|备课|微课|课堂实录'),
    ('练习册', r'(同步)?(练习册|课时练|课时作业|分层作业|随堂练习|作业本|课后作业|午练|晚练|周练本|周末作业|寒假作业|暑假作业)'),
    ('教辅整书', r'教材全解|全解全析|教材解读|教材帮|教材完全解读|一遍过|必刷题|五年中考|五三|典中点|实验班|学霸笔记|尖子生|举一反三|培优新方法|思维导图|笔记大全'),
    ('教师用书', r'教师用书|教师参考|教师版答案|答案册|解析册|参考答案\s*$|^答案\s*$|^解析\s*$'),
    ('教材课本', r'电子课本|电子教材|教材|课本'),
    ('答题卡', r'答题卡|答题纸|答题卷|机读卡'),
    ('语言素材', r'单词表|词汇表|短语表|作文素材|优秀范文|听力材料|听力音频|听力原文|朗读音频'),
    ('背诵手册', r'必背|背诵|速记|记忆口诀|口诀'),
]
RULES = [(k, re.compile(v, re.I)) for k, v in RULES]

# 明显是试卷的词：用于「教材课本」这类弱规则的排除
PAPER = re.compile(r'试卷|测试卷|检测卷|真题|模拟|期中|期末|月考|单元测试|周测|模拟卷|联考|学业水平|质量监测|摸底')
# 有这些词的，即使是"同步练习"也属试卷类
KEEP = re.compile(r'专项|专题|压轴|培优|拔高|训练卷|练习卷|小题狂做|大题|选择|填空|计算|实验探究')


def why(name, path):
    j = path + '/' + name
    for tag, pat in RULES:
        if not pat.search(name) and not (tag in ('教材课本', '练习册', '教辅整书') and pat.search(path)):
            continue
        if tag == '教材课本' and PAPER.search(name):
            continue
        if tag == '练习册' and KEEP.search(name) and not re.search(r'练习册|课时练|作业', name):
            continue
        return tag, pat.search(name).group(0) if pat.search(name) else pat.search(path).group(0)
    return '', ''


def main():
    run = '--run' in sys.argv
    d = sqlite3.connect(DB)
    d.row_factory = sqlite3.Row
    rows = d.execute("select id,path,name,subject,grade,category,parse_status,question_count,answer_count,"
                     "internal_only from resources").fetchall()
    hit = []
    for r in rows:
        tag, kw = why(r['name'] or '', r['path'] or '')
        if tag:
            hit.append((r, tag, kw))
    print('全库资源 %d 卷，命中教辅特征 %d 卷（%.1f%%）' % (len(rows), len(hit), 100.0 * len(hit) / max(1, len(rows))))
    c1 = collections.Counter(h[1] for h in hit)
    print('  类型:', dict(c1.most_common()))
    c2 = collections.Counter((h[0]['subject'] or '?') for h in hit)
    print('  科目:', dict(c2.most_common()))
    c3 = collections.Counter((h[0]['parse_status'] or '?') for h in hit)
    print('  解析状态:', dict(c3.most_common()))
    nq = sum(h[0]['question_count'] or 0 for h in hit)
    print('  涉及题目 %d 道' % nq)
    for h in hit[:15]:
        print('   %-6s %-28s %s' % (h[1], (h[0]['subject'] or ''), (h[0]['name'] or '')[:60]))

    out = os.path.join(ROOT, 'data', 'export', '教辅剔除清单.csv')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['id', 'subject', 'grade', 'type', 'keyword', 'parse_status', 'question_count', 'answer_count', 'name', 'path'])
        for r, tag, kw in hit:
            w.writerow([r['id'], r['subject'], r['grade'], tag, kw, r['parse_status'],
                        r['question_count'], r['answer_count'], r['name'], r['path']])
    print('清单 -> %s' % out)

    if not run:
        print('（预览，未改库）')
        return
    ids = [h[0]['id'] for h in hit]
    d.executemany("update resources set category='教辅', internal_only=1 where id=?", [(i,) for i in ids])
    d.executemany("update questions set pickable=0 where resource_id=?", [(i,) for i in ids])
    d.commit()
    print('已标记 %d 卷：category=教辅、internal_only=1、题目全部不可挑' % len(ids))


if __name__ == '__main__':
    main()
