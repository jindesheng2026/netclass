# -*- coding: utf-8 -*-
"""学段/年级判别 —— 解析入库的前置闸（唯一来源）

为什么单独一个模块：catalog.infer() 过去把「目录里的 小学/初中/高中」当第一优先，
卷名里的年级词只用来定 grade。文件归档一错（初中/高中卷被放进 小学\\一年级\\化学\\…），
就成了 stage=小学 + grade=高一 的自相矛盾，或者整卷按小学规则解析。

判别顺序（命中即返回）：
  A 卷名里的显式学段词：初一二三 / 高一二三 / 小升初 / 中考（含「初中毕业暨高中招生」这类别名）
      / 高考（「新高考地区」这种标签不算）
  B 路径里的显式年级词（同上，但不动「小学/初中/高中」目录名本身）
  C 归档目录的 小学/初中/高中
  D 学科知识点专属词（导数、圆锥曲线、摩尔、电磁感应…）
  E 路径文字里提到的学段

铁律一：**卷名压过路径**。路径里的「小升初」「小学」不能把「初一开学考」判成六年级。
铁律二：**关键词要防子串误吞**：「期中考试」含「中考」、「高中阶段学校招生考试」是中考、
「初中毕业暨高中招生」是中考、「新高考地区」不是高三。
铁律三：**知识点排在目录之后**。目录是人工归档，比关键词投票可信；知识点只补
「目录说不出学段」的那部分（其他/专项训练目录），否则高中物理的「欧姆定律」、
高中的「一元二次方程」会把整卷拉回初中。
知识点词表只收**专属词**：面积、周长、抛物线、因数、欧姆定律、一元二次方程、二次函数、
化学方程式、立体几何、复数、简便运算、合数 这类跨学段通用词一律不进表。
"""
import re

GRADE_STAGE = {'一年级': '小学', '二年级': '小学', '三年级': '小学', '四年级': '小学',
               '五年级': '小学', '六年级': '小学', '七年级': '初中', '八年级': '初中',
               '九年级': '初中', '高一': '高中', '高二': '高中', '高三': '高中'}

# 「初中毕业暨高中招生」这类中考官方名：字面有「高中」但不是高中卷
ZHONGKAO_ALIAS = re.compile(
    r'初中毕业[暨及和]?[^/]{0,6}?高中'
    r'|初中毕业生?学业'
    r'|高中阶段(?:教育)?学校招生'
    r'|高中招生考试'
    r'|初中升学考试|初中毕业升学|中考'
)

# 高中专属知识点（初中教材不出现）
GAO_ZHONG_KP = [
    '导数', '极值点', '圆锥曲线', '双曲线', '离心率', '等差数列', '等比数列',
    '空间向量', '排列组合', '二项式', '正态分布', '极坐标', '参数方程',
    '微积分', '牛顿第二定律', '动量守恒', '机械振动', '机械波', '电磁感应', '洛伦兹力',
    '安培力', '带电粒子', '电场强度', '电势', '电容', '交变电流', '理想气体', '热力学',
    '光电效应', '原子核', '核裂变', '物质的量', '摩尔', '离子反应', '氧化还原', '化学平衡',
    '电离平衡', '盐类水解', '电化学', '有机化学', '乙醇', '乙酸', '酯化', '加成反应',
    '同分异构', '元素周期律', '化学键', '孟德尔', '减数分裂', '基因表达', '基因工程',
    '内环境', '种群密度',
]
# 初中专属知识点（小学不讲）
CHU_ZHONG_KP = [
    '二元一次方程', '反比例函数', '全等三角形', '相似三角形', '勾股定理', '锐角三角函数',
    '平方根', '立方根', '杠杆', '滑轮', '电功率', '阿基米德原理', '浮力', '物态变化',
    '凸透镜成像', '质量守恒', '酸碱盐', '金属活动性', '溶解度', '氧气制取',
    '燃烧条件', '化合价', '食物链', '血液循环',
]
# 小学专属知识点（只收小学教材独有说法）
XIAO_XUE_KP = [
    '四则运算', '竖式计算', '脱式计算', '乘法口诀', '小数加减', '元角分', '时分秒',
    '平年闰年', '鸡兔同笼', '植树问题', '归一问题', '质数', '最大公因数',
    '最小公倍数', '约分', '通分', '条形统计图', '折线统计图', '扇形统计图',
    '位置与方向', '乘法分配律',
]

GRADE_CN = [('一年级', r'一年级|一年[级級]|\b1年级'), ('二年级', r'二年级|二年[级級]|\b2年级'),
            ('三年级', r'三年级|三年[级級]|\b3年级'), ('四年级', r'四年级|四年[级級]|\b4年级'),
            ('五年级', r'五年级|五年[级級]|\b5年级'),
            ('六年级', r'六年级|六年[级級]|\b6年级'),
            ('七年级', r'七年级|七年[级級]|\b7年级'), ('八年级', r'八年级|八年[级級]|\b8年级'),
            ('九年级', r'九年级|九年[级級]|\b9年级|初([一二三])|初[一二三]年级?')]

CN_J = {'一': '七年级', '二': '八年级', '三': '九年级'}
CN_G = {'一': '高一', '二': '高二', '三': '高三'}


def _clean(s):
    # 「期中考试」「期中考前」里的「中考」是「期中+考」，不是中考（D219 的老坑）
    return re.sub(r'期中\s*考[试查测核卷题]?', '期中', s or '')


def _scan(text):
    """在一段文字里找显式学段/年级词；返回 dict 或 None"""
    j = _clean(text)
    if '小升初' in j:
        return {'stage': '小学', 'grade': '六年级', 'why': '含「小升初」', 'kp': ''}

    m = ZHONGKAO_ALIAS.search(j)
    if m:
        return {'stage': '初中', 'grade': '九年级', 'why': '中考（%s）' % m.group(0)[:14], 'kp': ''}

    m = re.search(r'初([一二三])', j)
    if m:
        return {'stage': '初中', 'grade': CN_J[m.group(1)], 'why': '含「初%s」' % m.group(1), 'kp': ''}

    m = re.search(r'高([一二三])', j)
    if m:
        return {'stage': '高中', 'grade': CN_G[m.group(1)], 'why': '含「高%s」' % m.group(1), 'kp': ''}

    # 「新高考地区」是命题范围标签，不代表高三
    if re.search(r'(?<!新)高考|高三', j):
        return {'stage': '高中', 'grade': '高三', 'why': '高考/高三', 'kp': ''}

    m = re.search(r'必修\s*[一二]', j)
    if m and '选择性必修' not in j:
        return {'stage': '高中', 'grade': '高一', 'why': '必修一/二', 'kp': ''}

    for g, pat in GRADE_CN:
        if re.search(pat, j):
            return {'stage': GRADE_STAGE.get(g, ''), 'grade': g, 'why': '年级词「%s」' % g, 'kp': ''}
    return None


def judge(name, path_parts=()):
    """返回 dict(stage, grade, why, kp)；判不出来时 stage/grade 为空串

    顺序：卷名 → 路径年级词 → 归档目录 → 知识点 → 路径文字
    """
    parts = [p for p in (path_parts or []) if p]
    name = name or ''

    r = _scan(name)
    if r:
        return r

    path_text = '/'.join(parts)
    r = _scan(path_text)
    if r:
        return r

    for s in ('小学', '初中', '高中'):
        if s in parts:
            return {'stage': s, 'grade': '', 'why': '归档目录', 'kp': ''}

    flat = (name + '/' + path_text).replace(' ', '')
    for word in GAO_ZHONG_KP:
        if word in flat:
            return {'stage': '高中', 'grade': '', 'why': '知识点「%s」' % word, 'kp': word}
    for word in CHU_ZHONG_KP:
        if word in flat:
            return {'stage': '初中', 'grade': '', 'why': '知识点「%s」' % word, 'kp': word}
    for word in XIAO_XUE_KP:
        if word in flat:
            return {'stage': '小学', 'grade': '', 'why': '知识点「%s」' % word, 'kp': word}

    for s in ('小学', '初中', '高中'):
        if s in flat:
            return {'stage': s, 'grade': '', 'why': '路径里提到', 'kp': ''}
    return {'stage': '', 'grade': '', 'why': '', 'kp': ''}


def resolve(name, path_parts=(), dir_grade=''):
    """落地版：stage 定了，grade 尽量补齐（卷名 > 路径年级词 > 目录 grade 同段）"""
    r = judge(name, path_parts)
    if not r['grade']:
        joined = '/'.join([p for p in (path_parts or []) if p] + [name or ''])
        for g, pat in GRADE_CN:
            if re.search(pat, joined):
                r['grade'] = g
                break
        if not r['grade']:
            for pat, mp in ((r'初([一二三])', CN_J), (r'高([一二三])', CN_G)):
                m = re.search(pat, joined)
                if m:
                    r['grade'] = mp[m.group(1)]
                    break
    if not r['grade'] and dir_grade and (not r['stage'] or GRADE_STAGE.get(dir_grade, '') == r['stage']):
        r['grade'] = dir_grade
    return r


def consistent(stage, grade):
    """grade 与 stage 是否自洽（grade 为空视为自洽）"""
    if not grade:
        return True
    gs = GRADE_STAGE.get(grade, '')
    return not gs or not stage or gs == stage
