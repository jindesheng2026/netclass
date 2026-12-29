# -*- coding: utf-8 -*-
"""题级难度打分（D194）。

老的 questions.difficulty 是按文件名猜的卷级标签——全库 84.5% 都是「中」，
同一份卷里所有题一个值，和题号位置也不相关，拿它筛难度等于没筛。
这里按题目本身的可算特征打分，输出 0-100、五星档、压轴标记，写进
diff_score / diff_star / is_final，不改老字段。

特征：
  卷内位置   seq/src_seq 在整卷里的相对位置（真题越靠后越难）
  设问数     (1)(2)(3) / ①②③ 的个数
  高认知词   证明、探究、取值范围、是否存在、说明理由…
  题型权重   按学段分开：小学的口算不能和初中的综合计算同权
  知识点数   points 标签个数（跨章节＝综合）
  图形依赖   含「如图」、图数
  题干长度   800 字封顶线性映射
"""
import re

# 只有数理化参与星级（2026-12-07 老师定）：语文/英语等简答题的难度几乎全由
# 「答案写多长、设问有几个」决定，同一份卷里 1~20 题评分曲线是平的或倒挂的，
# 硬套分位阈值出来的星号不可信。这些学科的题 diff_score/diff_star/is_final 一律 0，
# 组卷时星级条件对它们不生效。
STAR_SUBJECTS = ('数学', '物理', '化学')


def subj_scored(subject):
    """这个学科参不参与题级星级。"""
    return (subject or '').strip() in STAR_SUBJECTS


HI_VERBS = re.compile(
    r'证明|探究|说明理由|简述理由|理由|取值范围|最值|最大值|最小值|'
    r'是否存在|是否成立|猜想|设计实验|设计一个|为什么|解释|推断|归纳|论证')
SUBQ = re.compile(r'[（(]\s*[1-9①-⑨]\s*[）)]|[①-⑨]')

# 题型权重按学段分：小学「计算」多是口算，不能给初中的 10 分权重
TYPE_W = {
    '小学': {'choice': 0.0, 'multi': 1.0, 'judge': 0.0, 'fill': 3.0, 'calc': 6.0, 'solve': 8.0},
    '初中': {'choice': 0.0, 'multi': 2.0, 'judge': 0.0, 'fill': 4.0, 'calc': 10.0, 'solve': 14.0},
    '高中': {'choice': 0.0, 'multi': 2.0, 'judge': 0.0, 'fill': 4.0, 'calc': 11.0, 'solve': 15.0},
}
DEFAULT_W = {'choice': 0.0, 'multi': 2.0, 'judge': 0.0, 'fill': 4.0, 'calc': 9.0, 'solve': 12.0}


def score_of(qtype, stem, kp_n=0, img_n=0, pos=0.0, stage='初中'):
    """0-100 的题级难度分。pos 是卷内相对位置 0..1。"""
    stem = stem or ''
    w = TYPE_W.get(stage or '初中', DEFAULT_W)
    s = 8.0
    # 位置只占 14 分：seq 是解析后重编号的，卷面顺序并不可靠，权重给高了会把
    # 「靠前的难题」误判成简单题（如选择题里的勾股应用）
    s += 14.0 * max(0.0, min(1.0, pos))
    s += 4.0 * min(4, len(SUBQ.findall(stem)))
    s += 5.0 * min(4, len(set(HI_VERBS.findall(stem))))
    s += w.get(qtype, 9.0)
    s += 2.5 * min(4, kp_n or 0)
    s += 2.0 if '如图' in stem else 0.0
    s += min(3, img_n or 0) * 1.0
    s += 18.0 * min(len(stem) / 600.0, 1.0)
    # 极短且没有任何设问/认知词（「计算：71+18＝」这类纯口算）：一眼出结果，
    # 不管在卷子什么位置都不该算中等题。用收缩而不是封顶，免得一堆题同分把分位阈值压塌
    if len(stem) < 40 and not SUBQ.findall(stem) and not HI_VERBS.findall(stem):
        s = 8.0 + (s - 8.0) * 0.45
    return round(min(100.0, s), 1)


def rich_of(stem, kp_n=0):
    """题面是否「有嚼头」：多设问 / 多高认知词 / 跨知识点，任一满足。"""
    stem = stem or ''
    return 1 if (len(SUBQ.findall(stem)) >= 2
                 or len(set(HI_VERBS.findall(stem))) >= 2
                 or (kp_n or 0) >= 3) else 0


def is_final(qtype, rich, pos, top_rank, has_answer):
    """压轴题：卷面后半段 + 本卷内难度排名靠前 + 有答案 + 解答/计算类，且题面有嚼头。
    比绝对分阈值稳——不同卷难度分布差很多，同一份卷里排前面才是真压轴。"""
    if not has_answer or qtype not in ('solve', 'calc', 'fill'):
        return 0
    if pos < 0.5 or not top_rank:
        return 0
    return 1 if rich else 0


def star_of(sc, p20, p45, p75, p92):
    if sc < p20:
        return 1
    if sc < p45:
        return 2
    if sc < p75:
        return 3
    if sc < p92:
        return 4
    return 5


# 5 星不叫「压轴」：压轴是 is_final 的独立标记（每卷前 1/6），
# 名称混用会让老师把「五星但不在卷尾」的选择题当成压轴题
STAR_CN = {1: '一星·基础', 2: '二星·较易', 3: '三星·中等', 4: '四星·较难', 5: '五星·最难'}

# 学段分位阈值。全量重算后由 _diff_build.py 写进 settings，单卷入库时直接读用，
# 保证「入库当场打星」和「全库回填」是同一套口径。默认值 = 2026-12-07 首次全库结果。
DEFAULT_THR = {'初中': (16.8, 27.9, 48.5, 67.4),
               '小学': (13.8, 17.5, 30.0, 41.4),
               '高中': (16.3, 25.5, 45.0, 68.3)}
THR_KEY = 'diff_thr'


def load_thr(conn):
    """读学段阈值；没有就退回默认。"""
    import json
    try:
        row = conn.execute("SELECT value FROM settings WHERE key=?", (THR_KEY,)).fetchone()
        if row and row[0]:
            got = json.loads(row[0])
            return {k: tuple(v) for k, v in got.items()}
    except Exception:
        pass
    return dict(DEFAULT_THR)


def save_thr(conn, thr):
    import json
    conn.execute("INSERT INTO settings(key,value) VALUES(?,?) "
                 "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                 (THR_KEY, json.dumps({k: list(v) for k, v in thr.items()})))
    conn.commit()


def _score_row(q, total, stage):
    """单题打分的公共入口（全量回填与单卷入库共用，避免两套口径）。"""
    import json
    pos = max(0.0, min(1.0, float(q['src_seq'] or q['seq'] or 1) / total))
    try:
        kp_n = len(json.loads(q['points'] or '[]'))
    except Exception:
        kp_n = 0
    try:
        img_n = len(json.loads(q['images'] or '[]'))
    except Exception:
        img_n = 0
    stem = q['stem'] or ''
    return score_of(q['qtype'], stem, kp_n, img_n, pos, stage), pos, rich_of(stem, kp_n), img_n, kp_n


def apply_rid(conn, rid):
    """解析入库后用：给这一卷的题打星级 + 压轴，写 diff_score / diff_star / is_final。
    卷级上下文（题号位置、卷内排名）这时都拿得到，不用等全量重算。
    返回打分的题数。"""
    row = conn.execute("SELECT question_count, stage, subject FROM resources WHERE id=?", (rid,)).fetchone()
    if not row:
        return 0
    # 非数理化不打星：直接在入库环节清 0，避免「入库当场打星」和全量回填两套口径打架
    if not subj_scored(row[2]):
        conn.execute("UPDATE questions SET diff_score=0, diff_star=0, is_final=0 WHERE resource_id=?", (rid,))
        return 0
    total = max(int(row[0] or 0), 1)
    stage = row[1] or '初中'
    thr = load_thr(conn).get(stage) or DEFAULT_THR['初中']
    rows = conn.execute("SELECT id, seq, src_seq, qtype, stem, points, images, has_answer "
                        "FROM questions WHERE resource_id=?", (rid,)).fetchall()
    if not rows:
        return 0
    recs = []
    for q in rows:
        sc, pos, rich, _img, _kp = _score_row(q, total, stage)
        recs.append((q['id'], sc, pos, rich, q['qtype'], q['has_answer'] or 0))
    # 压轴：同一份卷内按分排序取前 1/6（绝对分阈值跨卷不稳）
    cand = sorted([(sc, qid) for qid, sc, pos, rich, qt, ha in recs if ha and qt in ('solve', 'calc', 'fill')],
                  reverse=True)
    keep = max(1, len(cand) // 6)
    top = set(qid for i, (_sc, qid) in enumerate(cand) if i < keep)
    out = []
    for qid, sc, pos, rich, qt, ha in recs:
        out.append((sc, star_of(sc, *thr),
                    is_final(qt, rich, pos, qid in top, ha), qid))
    conn.executemany("UPDATE questions SET diff_score=?, diff_star=?, is_final=? WHERE id=?", out)
    return len(out)
