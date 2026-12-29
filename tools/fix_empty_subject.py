# -*- coding: utf-8 -*-
"""给 subject 为空的卷按「卷名/路径关键词 + 题干内容打分」判科目，写回 resources.subject。

用法：
  python tools/fix_empty_subject.py            # dry-run，只打印分布
  python tools/fix_empty_subject.py --run      # 写库，并清掉 cond_reason='未标科目'

判定顺序：
  1) 路径/卷名里出现唯一学科词（含「奥数」「计算训练」这类同义词）→ 采用
  2) 否则取该卷最多 40 道题的 stem 做关键词打分，第一名 >=6 分且 >=2 倍第二名 → 采用
  3) 其余保持空科目（多学科合卷、纯图片卷、判不准），继续留在池外
写回后必须跑 tools/build_pickable.py 让题回池。
"""
import sqlite3, sys, re, collections, os

DB = r'E:\jin\netclass\data\app.db'
USE_CONTENT = False   # 内容打分已实测误判率高，默认不用

# 学科词（用于卷名/路径）。顺序即优先级，先匹配长的，避免「道德与法治」被「法治」漏掉
PATH_WORDS = [
    ('道德与法治', '道法'), ('道法', '道法'), ('政治', '道法'),
    ('数学', '数学'), ('奥数', '数学'), ('计算训练', '数学'),
    ('华杯赛', '数学'), ('希望杯', '数学'), ('迎春杯', '数学'),
    ('物理', '物理'), ('化学', '化学'), ('生物', '生物'),
    ('语文', '语文'), ('英语', '英语'), ('历史', '历史'), ('地理', '地理'),
    ('科学', '科学'), ('信息技术', '信息技术'),
]

# 内容关键词（在题干里数命中次数）
KW = {
    '数学': ['计算', '方程', '函数', '求证', '证明', '∠', '△', '面积', '周长', '体积', '化简', '不等式',
             '小数', '分数', '整数', '余数', '几何', '三角形', '平方', '周长', '比例', '解：', 'x=', '求值'],
    '物理': ['电流', '电压', '电阻', '电路', '密度', '压强', '浮力', '重力', '速度', '加速度', '牛顿',
             '功率', '机械能', '透镜', '光的', '声音', '物态', '比热容', '欧姆'],
    '化学': ['化学式', '溶液', '反应', '元素', '氧化', '酸', '碱', '盐', '分子', '原子', '离子',
             '化合价', '质量守恒', '实验现象', '催化剂', '燃烧'],
    '生物': ['细胞', '遗传', '生态', '光合作用', '呼吸作用', '染色体', '基因', '组织', '器官', '种群',
             '食物链', '显微镜', '细胞膜'],
    '语文': ['下列词语', '下列句子', '古诗', '文言文', '阅读', '作者', '修辞', '注音', '字形', '成语',
             '默写', '病句', '标点', '加点字', '翻译'],
    '英语': ['choose', 'the best', 'English', 'word', 'sentence', 'passage', 'blank', 'A.', 'B.',
             '根据首字母', '完成句子', '单项选择', '词汇'],
    '历史': ['历史', '朝代', '革命', '战争', '世纪', '皇帝', '王朝', '条约', '运动', '起义', '改革'],
    '地理': ['经纬', '气候', '地形', '半球', '地图', '等高线', '季风', '板块', '人口', '河流', '洲'],
    '道法': ['道德', '法治', '宪法', '公民', '权利', '义务', '未成年人', '法律', '国家机关', '核心价值观'],
}


def pick_by_path(name, path):
    text = (path or '') + ' ' + (name or '')
    hits = []
    for w, s in PATH_WORDS:
        if w in text and s not in hits:
            hits.append(s)
    return hits


def pick_by_content(stems):
    score = collections.Counter()
    for kw, subs in KW.items():
        for s in subs:
            for st in stems:
                if kw in (st or ''):
                    score[kw] += 1
    if not score:
        return None, dict(score)
    ranked = score.most_common()
    top, topv = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0
    if topv >= 6 and topv >= 2 * max(second, 1):
        return top, dict(ranked[:4])
    return None, dict(ranked[:4])


def main():
    run = '--run' in sys.argv
    c = sqlite3.connect(DB, timeout=60)
    c.text_factory = str
    cur = c.cursor()
    rows = cur.execute("""select r.id, r.name, r.path from resources r
        where coalesce(trim(r.subject),'')=''
          and exists (select 1 from questions q where q.resource_id=r.id)""").fetchall()
    print('待判卷', len(rows))
    plan = {}       # rid -> (subject, 依据)
    why = collections.Counter()
    for rid, name, path in rows:
        hits = pick_by_path(name, path)
        if len(hits) == 1:
            plan[rid] = (hits[0], '卷名/路径')
            continue
        if len(hits) > 1:
            why['路径多学科（合卷）'] += 1
            continue
        # 内容打分只在卷名/路径完全无线索时用，且已实测不可靠（把「生地试卷」判成生物、
        # 把「小升初真题集」判成英语/物理），默认关闭，宁可留在池外等人工。
        if not USE_CONTENT:
            why['判不准'] += 1
            continue
        stems = [r[0] for r in cur.execute(
            "select stem from questions where resource_id=? order by id limit 40", (rid,))]
        subj, detail = pick_by_content(stems)
        if subj:
            plan[rid] = (subj, '内容打分')
        else:
            why['判不准'] += 1
    dist = collections.Counter(v[0] for v in plan.values())
    print('可判', len(plan), dist.most_common())
    print('依据', collections.Counter(v[1] for v in plan.values()).most_common())
    print('放弃', why.most_common())
    qn = 0
    for rid in plan:
        qn += cur.execute("select count(*) from questions where resource_id=?", (rid,)).fetchone()[0]
    print('涉及题目', qn)
    if not run:
        for rid, (s, by) in list(plan.items())[:10]:
            nm = cur.execute("select name from resources where id=?", (rid,)).fetchone()[0]
            print('  样例', s, by, '|', (nm or '')[:40])
        print('dry-run 结束，加 --run 写库')
        return
    for rid, (s, by) in plan.items():
        cur.execute("update resources set subject=? where id=? and coalesce(trim(subject),'')=''", (s, rid))
    c.commit()
    print('写回 subject', len(plan), '卷')
    n = 0
    for rid, (s, by) in plan.items():
        cur.execute("""update questions set cond_bad=0, cond_reason=NULL
            where resource_id=? and cond_reason='未标科目'""", (rid,))
        n += cur.rowcount
    c.commit()
    print('解除「未标科目」标记', n, '题（回池交给 build_pickable）')
    c.close()


if __name__ == '__main__':
    main()
