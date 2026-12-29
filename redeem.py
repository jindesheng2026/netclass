# -*- coding: utf-8 -*-
"""拼多多卡密 → 自动组卷通道。

买家拿到 12 位验证码（或订单条形码），在 /redeem 输码即可进入组卷页，
按「深圳 · 北师大版 · 某年级上册/下册」生成整套试卷：
  单元卷 每单元 2 份（难度中）
  期中 5 份、期末 5 份（难度难）

卡密由老师在 /teacher/codes 批量生成后随货发放。
"""
import io
import os
import re
import csv
import json
import random
import hashlib
import time
import zipfile
from datetime import datetime

from flask import (Blueprint, render_template, request, redirect, url_for,
                   session, flash, abort, send_file, Response, jsonify)

import bnu
import editions
import pick_rules
import pool_gate
import paper_consistency

bp = Blueprint('rk', __name__)

# 由 app.py 注入，避免循环导入
DEPS = {}


def setup(app, **kw):
    DEPS.update(kw)
    app.register_blueprint(bp)


# ---------------- 基础 ----------------

def now():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def _int(v, default=0, lo=None, hi=None):
    """把请求参数安全转成整数，非法输入回落默认值"""
    try:
        n = int(str(v).strip())
    except (TypeError, ValueError):
        n = default
    if lo is not None and n < lo:
        n = lo
    if hi is not None and n > hi:
        n = hi
    return n


def ensure():
    db = DEPS['db']
    db.execute('''
    CREATE TABLE IF NOT EXISTS redeem_codes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        code_key TEXT,
        barcode TEXT,
        grade TEXT DEFAULT '',
        quota INTEGER DEFAULT 1,
        used INTEGER DEFAULT 0,
        status TEXT DEFAULT 'unused',
        batch TEXT DEFAULT '',
        note TEXT DEFAULT '',
        created_at TEXT NOT NULL,
        used_at TEXT,
        last_ip TEXT
    )''')
    try:                                   # 老库补列
        db.execute('ALTER TABLE redeem_codes ADD COLUMN code_key TEXT')
    except Exception:
        pass
    try:
        db.execute('CREATE INDEX IF NOT EXISTS idx_redeem_key ON redeem_codes(code_key)')
        db.execute('CREATE INDEX IF NOT EXISTS idx_redeem_bar ON redeem_codes(barcode)')
    except Exception:
        pass
    db.execute('''
    CREATE TABLE IF NOT EXISTS make_batches(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code_id INTEGER, code TEXT, grade TEXT, term TEXT, subject TEXT, edition TEXT,
        plan TEXT, npapers INTEGER DEFAULT 0, created_at TEXT, ip TEXT, user_id INTEGER
    )''')
    try:                                   # 老库补列：账号通道生成的批次
        db.execute('ALTER TABLE make_batches ADD COLUMN user_id INTEGER')
    except Exception:
        pass
    db.execute('''
    CREATE TABLE IF NOT EXISTS make_papers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_id INTEGER, seq INTEGER, title TEXT, kind TEXT, unit TEXT,
        difficulty TEXT, question_ids TEXT, total_score REAL DEFAULT 0,
        nq INTEGER DEFAULT 0, note TEXT
    )''')


def code_key(s):
    """把买家粘贴的内容压成纯码：去掉空格、横线、换行、不可见字符，统一大写"""
    return re.sub(r'[^0-9A-Z]', '', (s or '').upper())


def _fmt(digits):
    """12 位数字排成拼多多卡券的样子：6979 0590 8531"""
    s = str(digits).zfill(12)
    return '%s %s %s' % (s[0:4], s[4:8], s[8:12])


def _rand_code():
    """与拼多多卡券同格式：12 位纯数字，四位一组"""
    db = DEPS['db']
    for _ in range(500):
        s = ''.join(random.choice('0123456789') for _ in range(12))
        c = _fmt(s)
        if not db.q1('SELECT id FROM redeem_codes WHERE code_key=? OR code=?', (s, c)):
            return c
    raise RuntimeError('可用码段已用尽，联系管理员扩号段')


def _norm(s):
    return code_key(s)


def _code_row(raw):
    """兼容买家可能粘过来的各种写法：
    6979 0590 8531 / 6979-0590-8531 / 697905908531 / 带全角空格或换行 都认，
    另外也认拼多多订单号（SELLER 后台绑定的 barcode）。"""
    db = DEPS['db']
    k = code_key(raw)
    if not k:
        return None
    r = db.q1('SELECT * FROM redeem_codes WHERE code_key=?', (k,))
    if r:
        return r
    r = db.q1('''SELECT * FROM redeem_codes
                 WHERE REPLACE(REPLACE(REPLACE(code,'-',''),' ',''),char(160),'')=?''', (k,))
    if r:
        return r
    # 条形码：原样、规整后、以及库里存了空格/横线/不换行空格的都试
    r = db.q1('''SELECT * FROM redeem_codes
                 WHERE REPLACE(REPLACE(REPLACE(UPPER(COALESCE(barcode,'')),
                       '-',''),' ',''),char(160),'')=?''', (k,))
    if r:
        return r
    for probe in (raw.strip(), k):
        r = db.q1('SELECT * FROM redeem_codes WHERE barcode=?', (probe,))
        if r:
            return r
    return None


def _current():
    cid = session.get('rk')
    if not cid:
        return None
    return DEPS['db'].q1('SELECT * FROM redeem_codes WHERE id=?', (cid,))


def _require():
    c = _current()
    if not c:
        flash('请先输入验证码。')
        return None
    return c


# ---------------- 导出权限：卡密 或 已开通账号 ----------------

USER_DAILY_BATCH = 8          # 账号通道每天最多生成几套（防滥用）
GATE_TIP = ('你的账号还没有通过老师确认，暂时不能导出试卷。'
            '可以先用卡密进入组卷，或把账号发给老师开通：微信 18676788150。')


def _user():
    fn = DEPS.get('current_user')
    return fn() if fn else None


def _user_ok(u):
    if not u:
        return False
    if u.get('role') == 'teacher':
        return True
    return (u.get('approved') or 0) == 1


def _gate():
    """导出通道：('code', 卡密行) / ('user', 账号行) / (None, None)"""
    c = _current()
    if c:
        if (c.get('status') or '') == 'void':
            flash('这个卡密已作废，不能再用。有疑问联系老师：微信 18676788150。')
            return None, None
        return 'code', c
    u = _user()
    if _user_ok(u):
        return 'user', u
    return None, None


# ---------------- 组卷 ----------------

PAPER_ORDER = [('choice', '选择题'), ('fill', '填空题'), ('calc', '计算题'), ('solve', '解答题')]
QUOTA = {'choice': 10, 'fill': 6, 'calc': 2, 'solve': 7}
# 难度：单元卷用所选难度，期中/期末自动升一档（易→中→难），保证「试卷比练习难」
DIFFS = ['易', '中', '难']
DIFF_LABEL = {'易': '基础（易）', '中': '常规（中）', '难': '拔高（难）'}
DIFF_LEVELS = {'易': ['易', '中'], '中': ['中', '易'], '难': ['难', '中']}
DIFF_UP = {'易': '中', '中': '难', '难': '难'}
# 单题分值：选择 10×3 + 填空 6×3 + 计算 2×6 + 解答 7 题(5,5,5,5,6,7,7) = 100 分
SCORE = {'choice': 3, 'fill': 3, 'calc': 6}
SOLVE_SCORES = [5, 5, 5, 5, 6, 7, 7]
TOTAL_SCORE = 100

# 题干开头的来源标注：「（2023春·湖南岳阳·七年级统考期末）」「（24-25八年级上·重庆·月考）」
BRACKET_RE = re.compile(r'^[\s]*(?:【[^】]{0,30}】\s*)?[（(]([^）)]{3,60})[）)][\s]*')
EXAM_WORDS = ('期末', '期中', '月考', '统考', '校考', '联考', '模拟', '真题', '专题', '课时',
              '单元测试', '单元检测', '阶段', '学业', '质检', '一模', '二模', '调研', '竞赛',
              '开学', '分班', '周测', '同步', '复习', '练习', '测评', '检测')
BAD_IMG_RE = re.compile(r'【IMG:[^】]*\.(?:wmf|emf|WMF|EMF)】', re.I)
GRADE_RE = re.compile(r'([六七八九])年级')
# 解析残片混进题干（【考点】【分析】…）与「计算： ．」这类公式丢失的废题
LEAK_RE = re.compile(r'【\s*(?:考点|分析|解答|详解|点睛|点评|小问|解析|答案|思路点拨|解题过程|思路分析)\s*】')
# 选项里混进解析/下一题，比题干更宽松地认：半角冒号的「分析:」「答案:」「点拨:」也算
OPT_LEAK_RE = re.compile(r'【\s*(?:考点|分析|解答|详解|点睛|点评|小问|解析|答案|思路点拨|解题过程|思路分析)\s*】'
                         r'|思路解析|名师详解|方法或规律点拨|点拨[:：]|答案[:：]|分析[:：]|考点[:：]'
                         r'|巩固练习|强化类训练')
MARK_RE = re.compile(r'[①②③④⑤]')
IMG_RE = re.compile(r'【IMG:[^】]*】')
HOLE_RE = re.compile(r'[\u4e00-\u9fa5，、]\s{2,}[\u4e00-\u9fa5，、]')
HOLLOW_ANS_RE = re.compile(r'^(?:见解析|略|答案见解析|解析见答案|见答案|无|/|-|．|。)?$')


def _net(x):
    """去掉图片占位符后的净字数（【IMG:p1_2.png】会假装成 20 多个字）"""
    return len(IMG_RE.sub('', str(x)).strip())
EMPTY_RE = re.compile(r'(?:计算|化简|解方程|解不等式|解下列各题|求值|解)\s*[：:]\s*[．.。，,；;]?\s*$')
TAIL_RE = re.compile(r'(?:如图|如下图|图所示|图示)[^。．]{0,12}[．.。，,]\s*$')


def _bad_stem(s):
    if LEAK_RE.search(s):
        return True
    if EMPTY_RE.search(s):
        return True
    if HOLE_RE.search(IMG_RE.sub('▣', s)):   # 公式丢失后留下的「汉字 空格 汉字」空洞（图片先替换成占位符再判）
        return True
    if len(s) < 34 and TAIL_RE.search(s):
        return True
    return False


def _strip_source(text):
    """删掉题干开头的来源标注，返回 (干净题干, 标注里的年级或None)"""
    if not text:
        return text, None
    m = BRACKET_RE.match(text)
    if not m:
        return text, None
    inner = m.group(1)
    hit = (('·' in inner or '・' in inner) and (re.search(r'\d', inner) or any(w in inner for w in EXAM_WORDS))) \
        or (any(w in inner for w in EXAM_WORDS) and len(inner) <= 30)
    if not hit:
        return text, None
    gm = GRADE_RE.search(inner)
    return text[m.end():], (gm.group(1) + '年级' if gm else None)


# 这些词各册通用，不能当「本册独占」用来排除，否则会把别册整类题误杀
WIDE_WORDS = {'三角形', '全等', '平行', '垂直', '圆', '弦', '弧', '函数', '方程', '数据',
              '概率', '统计', '平均数', '方差', '命题', '证明', '切线', '扇形', '圆锥',
              '投影', '视图', '内角和', '中线', '高线', '多边形', '正多边形', '频率',
              '随机', '样本', '总体', '列表法', '公式法', '乘法公式', '平方差', '完全平方',
              '幂的运算', '直角三角形', '等腰三角形', '等边三角形', '角平分线', '反证法',
              '垂直平分线', '中位线', '统计图', '抽样调查', '普查', '个体', '频数', '极差',
              '标准差', '离散程度', '旋转', '平移', '轴对称', '中心对称', '图形变换',
              '自变量', '因变量', '关系式', '图象法'}


def _other_words(grade, term, edition='北师大版'):
    """其他册独占的知识点词：本册组卷时当排除词，避免上册卷混进下册题。
    只用有区分度的长词（如「勾股定理」「反比例函数」），通用几何/代数词不参与，否则误杀。"""
    mine = set()
    for _no, _n, ks in bnu.units(grade, term, edition):
        mine |= set(ks)
    other = set()
    table = bnu.RENJIAO_MATH if '人教' in (edition or '') else bnu.BNU_MATH
    for key, us in table.items():
        if key == (grade, term):
            continue
        for _no, _n, ks in us:
            other |= set(ks)
    return {w for w in (other - mine) if w not in WIDE_WORDS and len(w) >= 3}


# 组卷池缓存：卡密整套组卷一次请求要出 20+ 份卷，同一年级/版本重复拉 8 万行太慢。
_POOL_CACHE = {}
_POOL_TTL = 300


def clear_pool_cache():
    _POOL_CACHE.clear()


def _setting(key, default=None):
    try:
        return DEPS['db'].get_setting(key, default)
    except Exception:
        return default


def _load_pool(grade, subject, edition='北师大版'):
    """一次把该年级科目的候选题拉进内存，后续各卷从内存里抽，避免几十次全表随机排序。
    题目上打 v 标记：这道题的教材版本与所选版本一致，抽题时优先用。
    2026-12-29：走 pool_gate 统一闸门（pickable + 现行 pick_rules + 无 active 旗标 +
    排除 manual_block/pool_block + 学段/qscore/版本册次），不再只信历史 pickable。"""
    db = DEPS['db']
    qkind = DEPS['qkind']
    term = term_cache.get('term') or '上册'
    stages = pick_rules.parse_stages(_setting('pool_stages', '小学,初中'))
    qs_on = str(_setting('qscore_gate', '0') or '0').strip().lower() not in ('0', 'off', 'false', 'no')
    ckey = (grade, subject, edition, term, id(db), tuple(stages or ()), qs_on)
    hit = _POOL_CACHE.get(ckey)
    if hit and time.time() - hit[0] < _POOL_TTL:
        return hit[1], hit[2]

    gate = pool_gate.draw_sql_light('q', 'r', subject_expr='r.subject', stages=stages,
                                    include_answer=True, qscore=qs_on)
    where = ["r.grade=?", "r.subject=?", "q.stem NOT LIKE '（题干缺失%'"] + gate
    args = [grade, subject]
    if edition:
        core = edition.replace('版', '')
        if core:
            where.append("(COALESCE(r.edition,'')='' OR r.edition LIKE ?)")
            args.append('%' + core + '%')
    tshort = '上' if '上' in term else ('下' if '下' in term else '')
    if tshort:
        where.append("(COALESCE(r.book_term,'')='' OR r.book_term=?)")
        args.append(tshort)
    rows = db.qall(
        'SELECT q.id, q.resource_id, q.qtype, q.stem, q.options, q.analysis, q.points, '
        'q.answer, q.difficulty, q.pickable, q.has_answer, r.edition AS ed_name '
        'FROM questions q JOIN resources r ON r.id=q.resource_id WHERE '
        + ' AND '.join(where), tuple(args))
    # 现行 pick_rules.cond 很长：先轻量 SQL 过滤出候选（14k 左右），再分块对这批次
    # 候选执行完整 cond（实测 8.3s -> 0.7s + 0.45s），既实时执行现行闸门又不全表跑正则。
    valid_sql = set()
    if rows:
        cond = pick_rules.cond('q', 'r.subject')
        ids = [r['id'] for r in rows]
        for i in range(0, len(ids), 400):
            ch = ids[i:i + 400]
            sql = ('SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id '
                   'WHERE q.id IN (%s) AND (%s)' % (','.join('?' * len(ch)), cond))
            valid_sql.update(r['id'] for r in db.qall(sql, tuple(ch)))
    pool = {'choice': [], 'fill': [], 'calc': [], 'solve': []}
    soft = {'choice': [], 'fill': [], 'calc': [], 'solve': []}
    other = _other_words(grade, term, edition)   # 循环外算一次（原来每行都重算，80,149 次调用）
    for q in rows:
        if q.get('pickable') != 1 or q.get('has_answer') != 1:
            continue
        if q['id'] not in valid_sql:      # 不满足当前 pick_rules.cond
            continue
        stem, g = _strip_source(q['stem'] or '')
        if g and g != grade:            # 来源标注写了别的年级，直接不要
            continue
        if BAD_IMG_RE.search(stem):     # wmf/emf 在老 Word 里才有，网页和 docx 都显示不出
            continue
        if len(stem.strip()) < 8:
            continue
        if _bad_stem(stem):
            continue
        # 答案是「见解析/略/无」这类占位的，自动判分用不了，直接不进题库池
        if not (q['answer'] or '').strip() or HOLLOW_ANS_RE.match((q['answer'] or '').strip()):
            continue
        q['stem'] = stem
        # 现行闸门的 Python 侧校验（答案纯图/占位、页码页脚、题面结构），
        # 与 pick_rules/app/redeem 同口径；SQL 层已先拦掉大部分。
        probe = {'qtype': q['qtype'], 'stem': stem, 'options': q['options'] or '',
                 'answer': q['answer'] or '', 'has_answer': q.get('has_answer', 1)}
        if not pool_gate.content_ok(probe, subject=subject):
            continue
        if q['options']:
            q['options'] = BAD_IMG_RE.sub('', q['options'])
        q['kind'] = qkind(q)
        if q['kind'] == 'choice':
            try:
                ol = json.loads(q['options'] or '[]')
            except Exception:
                continue
            if len(ol) < 3 or len(ol) > 6:          # 选项残缺或被 OCR 拆碎，学生做不了
                continue
            if sum(len(str(x)) for x in ol) > 400:  # 选项膨胀，多半是解析串行
                continue
            if max(_net(x) for x in ol) > 80:       # 单个选项净长超 80：后续小问/解析/下一题被塞进选项
                continue
            if OPT_LEAK_RE.search(' '.join(str(x) for x in ol)):
                continue
            if any(len(MARK_RE.findall(str(x))) >= 2 and _net(x) > 40 and '。' in str(x) for x in ol):
                continue                            # 一个选项里挤了 ①②③ 带句读，是多小问综合题被切坏
        q['hay'] = (q['points'] or '') + stem + (q['options'] or '')
        q['hay2'] = q['analysis'] or ''
        q['h'] = min(3, len(HOLE_RE.findall(IMG_RE.sub('', stem))))   # 公式丢失留下的空洞数
        q['a'] = 1 if HOLLOW_ANS_RE.match((q['answer'] or '').strip()) else 0
        q['v'] = 1 if (edition or '') and (edition in (q['ed_name'] or '')) else 0
        k = q['kind']
        if k not in pool:
            continue
        soft[k].append(q)
        if not other or not any(w in q['hay'] for w in other):
            pool[k].append(q)
    if len(_POOL_CACHE) > 6:
        _POOL_CACHE.clear()
    _POOL_CACHE[ckey] = (time.time(), pool, soft)
    return pool, soft


# 当前请求用的学期与版本（_load_pool 需要按册算排除词/版本标记）
term_cache = {'term': '上册', 'edition': '北师大版'}


def _prefer(cand):
    """排序：版本一致 → 题干公式完整 → 答案不是占位，同档内随机。
    原卷 wmf 公式被剔掉会留下「如图， ，将边 沿 翻折」这种空洞，
    答案里也常有「见解析」占位——这类题仍留在池子里（免得凑不够题），但排最后。"""
    cand = list(cand)
    random.shuffle(cand)
    cand.sort(key=lambda q: (0 if q.get('v') else 1,
                             q.get('h') or 0,
                             0 if q.get('a') == 0 else 1))
    return cand


def _pick(pool, soft, kws, kind, n, levels, used, easy=False):
    """三级取题：题干强命中 → 解析命中 → 不排除词兜底，每级内再按难度顺序取"""
    if n <= 0:
        return []
    out = []
    for i, src in enumerate((pool, soft)):
        if len(out) >= n:
            break
        cand = src.get(kind) or []
        if kws:
            if i == 0:
                strong = [q for q in cand if any(k in q['hay'] for k in kws)]
                mid = [q for q in cand if any(k in q['hay2'] for k in kws)]
                rounds = [strong, mid]
            else:
                rounds = [[q for q in cand if any(k in q['hay'] or k in q['hay2'] for k in kws)]]
        else:
            rounds = [cand]
        for cand2 in rounds:
            if len(out) >= n:
                break
            cand2 = _prefer(cand2)
            for d in levels:
                if len(out) >= n:
                    break
                sub = [q for q in cand2 if (q['difficulty'] or '中') == d and q['id'] not in used]
                if easy and d == '中':
                    # 题库里标「易」的题太少（各年级仅百来道），做基础卷时优先挑题干短、无图的简单中档题
                    sub.sort(key=lambda q: (0 if q.get('v') else 1, len(q['stem'])))
                    sub = sub[:max(n * 3, 40)]
                    random.shuffle(sub)
                    sub.sort(key=lambda q: (0 if q.get('v') else 1, len(q['stem'])))
                for q in sub[:n - len(out)]:
                    out.append(dict(q))
                    used.add(q['id'])
    return out


def _assemble(pool, soft, kws, levels, used, easy=False):
    qs = []
    for kind, _label in DEPS['PAPER_KINDS']:
        qs += _pick(pool, soft, kws, kind, QUOTA[kind], levels, used, easy)
    # 某个单元题量不够时按缺口补齐：不然卷子只有 20 题、分数却顶着「满分 100」
    need = sum(QUOTA.values()) - len(qs)
    if need > 0:
        qs += _fill(pool, soft, need, used)
    _assign_score(qs)
    return qs


def _fill(pool, soft, need, used):
    """从池子里不限难度补题，优先版本对得上、公式完整、答案实的"""
    out = []
    for src in (pool, soft):
        for kind in ('choice', 'fill', 'calc', 'solve'):
            if len(out) >= need:
                break
            cand = [q for q in (src.get(kind) or []) if q['id'] not in used]
            cand = _prefer(cand)
            for q in cand:
                if len(out) >= need:
                    break
                out.append(dict(q))
                used.add(q['id'])
        if len(out) >= need:
            break
    return out


def _assign_score(qs):
    """固定题型分值；只有题量齐（25 题）时才把差额在解答题上找平到 100 分。
    题量不足（池子不够/被闸门剔除）时按自然分值算，绝不把短卷硬撑成「满分 100」。"""
    si = 0
    for q in qs:
        if q['kind'] == 'solve':
            q['score'] = SOLVE_SCORES[si] if si < len(SOLVE_SCORES) else 5
            si += 1
        else:
            q['score'] = SCORE.get(q['kind'], 3)
    total = sum(q['score'] for q in qs)
    d = TOTAL_SCORE - total
    if qs and d and len(qs) >= sum(QUOTA.values()):
        targets = ([q for q in qs if q['kind'] == 'solve']
                   or [q for q in qs if q['kind'] == 'calc'] or qs)
        step = 1 if d > 0 else -1
        left = abs(d)
        guard = 0
        while left > 0 and guard < 400:
            for q in targets:
                if left <= 0:
                    break
                if step < 0 and q['score'] <= 1:
                    continue
                q['score'] += step
                left -= 1
            guard += 1
    return sum(q['score'] for q in qs)


def _score(qs):
    """与 export_doc.score_summary 同口径：只累计 >0 的合法分值，非法/空值按 0。"""
    tot = 0.0
    for q in qs or []:
        try:
            v = float(q.get('score') or 0)
        except (TypeError, ValueError):
            continue
        if v > 0 and v == v:            # 排除 NaN
            tot += v
    return round(tot, 1)


def _build(grade, term, subject, want_unit, want_mid, want_final, edition='北师大版', diff='中'):
    db = DEPS['db']
    term_cache['term'] = term
    term_cache['edition'] = edition
    pool, soft = _load_pool(grade, subject, edition)
    if not any(soft.values()):
        return None, '这个年级科目还没有可用题目，先在题库里解析入库再试。'
    papers = []
    warn = []
    es = editions.short(edition)
    u_lv = DIFF_LEVELS.get(diff) or DIFF_LEVELS['中']
    x_diff = DIFF_UP.get(diff, '难')
    x_lv = DIFF_LEVELS[x_diff]

    used = set()                         # 批次级去重：整套 22 份卷共用，不重复抽同一题
    if want_unit:
        for i, (no, name, kws) in enumerate(bnu.units(grade, term, edition), 1):
            for copy in (1, 2):
                qs = _assemble(pool, soft, kws, u_lv, used, diff == '易')
                if len(qs) < sum(QUOTA.values()) * 0.6:
                    warn.append('%s题量不足（%d/%d）' % ((name or no), len(qs), sum(QUOTA.values())))
                papers.append({
                    'title': ('%s%s %s · %s %s · 单元卷%s'
                              % (grade, term, es, no, name, 'AB'[copy - 1])).replace('  ', ' '),
                    'kind': 'unit', 'unit': ('%s %s' % (no, name)).strip(),
                    'difficulty': diff,
                    'qs': qs, 'score': _score(qs)})

    for kind, cnt, label in (('mid', 5, '期中卷'), ('final', 5, '期末卷')):
        if (kind == 'mid' and not want_mid) or (kind == 'final' and not want_final):
            continue
        scope = bnu.scope(grade, term, kind, edition)
        kws = []
        for _no, _n, ks in scope:
            kws += ks
        for i in range(1, cnt + 1):
            qs = _assemble(pool, soft, kws, x_lv, used)
            papers.append({
                'title': '%s%s %s · %s（%d）' % (grade, term, es, label, i),
                'kind': kind, 'unit': label,
                'difficulty': x_diff, 'qs': qs, 'score': _score(qs)})

    return papers, '；'.join(warn[:6])


# ---------------- 视图 ----------------

@bp.route('/redeem', methods=['GET', 'POST'])
def redeem():
    ensure()
    if request.method == 'POST':
        raw = request.form.get('code') or ''
        r = _code_row(raw)
        if not r:
            flash('验证码或条形码不对，请核对短信/包装上的号码。')
            return render_template('redeem.html', u=None, stage='entry', msg='未找到这个号码')
        if r['status'] == 'void':
            flash('这个卡密已作废，不能再生成。有疑问联系老师：微信 18676788150。')
            return render_template('redeem.html', u=None, stage='entry', msg='该码已作废')
        if (r['used'] or 0) >= (r['quota'] or 1):
            # 次数用完也放进来：让买家还能找到自己之前生成的那几套卷
            flash('这个码的生成次数已经用完了，下面是之前生成的卷。需要更多请联系老师：18676788150。')
        session['rk'] = r['id']
        DEPS['db'].execute('UPDATE redeem_codes SET last_ip=? WHERE id=?',
                           (request.remote_addr or '', r['id']))
        return redirect(url_for('rk.make'))
    return render_template('redeem.html', u=None, stage='entry', msg='')


@bp.route('/make')
def make():
    ensure()
    kind, obj = _gate()
    if not kind:
        if _user():
            flash(GATE_TIP)
            return redirect(url_for('home'))
        flash('请先输入卡密，或登录已开通的账号。')
        return redirect(url_for('rk.redeem'))
    if kind == 'code':
        c = obj
        grade = c['grade'] or '七年级'
        left = (c['quota'] or 1) - (c['used'] or 0)
    else:
        u = obj
        grade = u.get('grade') or '七年级'
        c = {'code': u.get('name') or u['username'], 'quota': USER_DAILY_BATCH, 'used': 0, 'grade': grade}
        left = USER_DAILY_BATCH - _count_today(u['id'])
    lock_grade = bool(kind == 'code' and (obj.get('grade') or ''))
    city = request.args.get('city') or '深圳'
    ed = editions.edition_of(city) or '北师大版'
    # 这个码/这个账号之前生成过的卷：次数用完后买家还能回来下载
    db = DEPS['db']
    if kind == 'code':
        hist = db.qall('SELECT * FROM make_batches WHERE code_id=? ORDER BY id DESC LIMIT 30', (obj['id'],))
    else:
        hist = db.qall('SELECT * FROM make_batches WHERE user_id=? ORDER BY id DESC LIMIT 30', (obj['id'],))
    return render_template('make.html', u=None, c=c, grade=grade, city=city, mode=kind, left=left,
                           lock_grade=lock_grade, hist=hist,
                           terms=['上册', '下册'],
                           grades=['七年级', '八年级', '九年级'],
                           editions=editions.EDITIONS,
                           cur_edition=ed,
                           cities=editions.CITIES,
                           city_edition=editions.CITY_EDITION,
                           diffs=DIFFS, diff_label=DIFF_LABEL, cur_diff='中',
                           subjects=['数学'],
                           units=bnu.units(grade, '上册', ed),
                           per_unit=2, mid_n=5, final_n=5,
                           qtotal=sum(QUOTA.values()))


@bp.route('/make/plan')
def make_plan():
    """切换年级/学期/版本时刷新单元列表（前端小接口）"""
    grade = request.args.get('grade') or '七年级'
    term = request.args.get('term') or '上册'
    ed = request.args.get('edition') or '北师大版'
    us = [{'no': n, 'name': m} for n, m, _k in bnu.units(grade, term, ed)]
    return Response(json.dumps(us, ensure_ascii=False), mimetype='application/json')


def _count_today(uid):
    row = DEPS['db'].q1("SELECT COUNT(*) AS n FROM make_batches WHERE user_id=? AND created_at LIKE ?",
                        (uid, now()[:10] + '%'))
    return (row or {}).get('n') or 0


@bp.route('/make/go', methods=['POST'])
def make_go():
    ensure()
    kind, obj = _gate()
    if not kind:
        if _user():
            flash(GATE_TIP)
            return redirect(url_for('home'))
        flash('请先输入卡密，或登录已开通的账号。')
        return redirect(url_for('rk.redeem'))
    db = DEPS['db']
    held = False
    if kind == 'code':
        c = obj
        # 原子预占一次额度：两个窗口同时提交也只会成功一个
        with db.db() as conn:
            cur = conn.execute(
                'UPDATE redeem_codes SET used=COALESCE(used,0)+1, used_at=? '
                'WHERE id=? AND COALESCE(used,0) < COALESCE(quota,1)',
                (now(), c['id']))
            held = cur.rowcount == 1
            if held:
                conn.execute("UPDATE redeem_codes SET status='used' "
                             "WHERE id=? AND COALESCE(used,0)>=COALESCE(quota,1)", (c['id'],))
        if not held:
            flash('这个码的生成次数已用完。')
            return redirect(url_for('rk.make'))
        uid = 0
    else:
        uid = obj['id']
        if _count_today(uid) >= USER_DAILY_BATCH:
            flash('今天已经生成 %d 套了，明天再来；需要更多请联系老师 18676788150。' % USER_DAILY_BATCH)
            return redirect(url_for('rk.make'))
        c = {'id': 0, 'code': '', 'grade': obj.get('grade') or ''}

    def _release():
        """组卷失败时把预占的额度还回去"""
        if not held:
            return
        with db.db() as conn:
            conn.execute('UPDATE redeem_codes SET used=MAX(COALESCE(used,1)-1,0) WHERE id=?', (c['id'],))
            conn.execute("UPDATE redeem_codes SET status='unused' "
                         "WHERE id=? AND COALESCE(used,0)<COALESCE(quota,1)", (c['id'],))

    # 绑定了年级的码只能用该年级，防止买七年级的码去出九年级卷
    if kind == 'code' and (c.get('grade') or ''):
        grade = c['grade']
    else:
        grade = request.form.get('grade') or c['grade'] or '七年级'
    term = request.form.get('term') or '上册'
    subject = '数学'
    city = request.form.get('city') or ''
    edition = request.form.get('edition') or editions.edition_of(city) or '北师大版'
    diff = request.form.get('diff') or '中'
    if diff not in DIFFS:
        diff = '中'
    want_unit = request.form.get('unit') == '1'
    want_mid = request.form.get('mid') == '1'
    want_final = request.form.get('final') == '1'
    if not (want_unit or want_mid or want_final):
        _release()
        flash('至少勾选一项要生成的卷型。')
        return redirect(url_for('rk.make'))

    papers, warn = _build(grade, term, subject, want_unit, want_mid, want_final, edition, diff)
    if not papers:
        _release()
        flash(warn or '没有生成出试卷，换个年级试试。')
        return redirect(url_for('rk.make'))

    db = DEPS['db']
    plan = {'unit': want_unit, 'mid': want_mid, 'final': want_final,
            'per_unit': 2, 'mid_n': 5, 'final_n': 5,
            'city': city, 'edition': edition, 'diff': diff}
    bid = db.execute('''INSERT INTO make_batches(code_id,code,grade,term,subject,edition,plan,npapers,created_at,ip,user_id)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?)''',
                     (c['id'], c['code'], grade, term, subject, edition,
                      json.dumps(plan, ensure_ascii=False), len(papers), now(),
                      request.remote_addr or '', uid))
    for i, p in enumerate(papers, 1):
        db.execute('''INSERT INTO make_papers(batch_id,seq,title,kind,unit,difficulty,question_ids,
                      total_score,nq,note) VALUES(?,?,?,?,?,?,?,?,?,?)''',
                   (bid, i, p['title'], p['kind'], p['unit'], p['difficulty'],
                    json.dumps([q['id'] for q in p['qs']]), p['score'], len(p['qs']), warn[:200]))

    if warn:
        flash('部分卷题量不足：' + warn)
    return redirect(url_for('rk.batch', bid=bid))


def _own_batch(bid):
    b = DEPS['db'].q1('SELECT * FROM make_batches WHERE id=?', (bid,))
    if not b:
        abort(403)
    c = _current()
    if c and b['code_id'] == c['id']:
        return b
    u = _user()
    if u and b.get('user_id') and b['user_id'] == u['id']:
        return b
    abort(403)


@bp.route('/make/batch/<int:bid>')
def batch(bid):
    ensure()
    b = _own_batch(bid)
    ps = DEPS['db'].qall('SELECT * FROM make_papers WHERE batch_id=? ORDER BY seq', (bid,))
    for p in ps:
        qs, dropped = _fetch(json.loads(p['question_ids'] or '[]'), report=True)
        p['live_nq'] = len(qs)
        p['live_score'] = _score(qs)
        p['dropped_n'] = len(dropped)
    groups = []
    for p in ps:
        if not groups or groups[-1]['name'] != p['unit']:
            groups.append({'name': p['unit'], 'kind': p['kind'], 'items': []})
        groups[-1]['items'].append(p)
    return render_template('make_batch.html', u=None, b=b, groups=groups, total=len(ps))


@bp.route('/make/paper/<int:pid>')
def paper(pid):
    ensure()
    p = DEPS['db'].q1('SELECT * FROM make_papers WHERE id=?', (pid,))
    if not p:
        abort(404)
    _own_batch(p['batch_id'])
    ids = json.loads(p['question_ids'] or '[]')
    qs, dropped = _fetch(ids, report=True)
    total = _score(qs)
    return render_template('make_paper.html', u=None, p=p, qs=qs, total=total,
                           dropped=dropped, dropped_n=len(dropped), orig_n=len(ids),
                           kinds=dict(DEPS['PAPER_KINDS']), score_map=DEPS['KIND_SCORE'],
                           with_answer=request.args.get('ans') == '1')


def _fetch(ids, report=False):
    """按当前组卷闸门取题；缺失/出池/不合闸的题剔除并重算分值与提示，不静默保留。"""
    ids = [int(i) for i in (ids or []) if str(i).isdigit()]
    if not ids:
        return ([], []) if report else []
    rows = DEPS['db'].qall(
        'SELECT q.*, r.subject AS _subject, r.internal_only AS internal_only, r.dup_of AS dup_of, '
        'EXISTS(SELECT 1 FROM manual_block mb WHERE mb.qid=q.id) AS _manual, '
        'EXISTS(SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1) AS _blocked, '
        'EXISTS(SELECT 1 FROM quality_flags qf WHERE qf.qid=q.id AND qf.active=1 '
        'AND COALESCE(qf.sev,0)>=1) AS _flagged '
        'FROM questions q JOIN resources r ON r.id=q.resource_id '
        'WHERE q.id IN (%s)' % ','.join('?' * len(ids)), tuple(ids))
    m = {r['id']: dict(r) for r in rows}
    kept, dropped = paper_consistency.split_valid_ids(
        ids, m, lambda q: pool_gate.question_problems(q))
    out = []
    qkind = DEPS['qkind']
    si = 0
    for seq, (_orig_idx, qid) in enumerate(kept, 1):
        q = dict(m[qid])
        q['seq'] = seq
        q['kind'] = qkind(q)
        if q['kind'] == 'solve':
            q['score'] = SOLVE_SCORES[si] if si < len(SOLVE_SCORES) else 5
            si += 1
        else:
            q['score'] = SCORE.get(q['kind'], 3)
        stem, _g = _strip_source(q['stem'] or '')
        q['stem'] = BAD_IMG_RE.sub('', stem or '')
        try:
            q['options_list'] = json.loads(q.get('options') or '[]')
        except Exception:
            q['options_list'] = []
        q['options_list'] = [BAD_IMG_RE.sub('', str(o)) for o in q['options_list']]
        out.append(q)
    return (out, dropped) if report else out


@bp.route('/make/paper/<int:pid>/docx')
def paper_docx(pid):
    ensure()
    p = DEPS['db'].q1('SELECT * FROM make_papers WHERE id=?', (pid,))
    if not p:
        abort(404)
    _own_batch(p['batch_id'])
    ans = request.args.get('ans') == '1'
    ids = json.loads(p['question_ids'] or '[]')
    qs, dropped = _fetch(ids, report=True)
    if not qs:
        flash('这份卷的题目已全部失效，请重新生成。')
        return redirect(url_for('rk.batch', bid=p['batch_id']))
    b0 = DEPS['db'].q1('SELECT edition FROM make_batches WHERE id=?', (p['batch_id'],))
    ed0 = (b0 or {}).get('edition') or '北师大版'
    sub = '%s · 难度 %s · 满分 %s 分' % (ed0, p['difficulty'] or '中', '%g' % _score(qs))
    if dropped:
        sub += ' · 已剔除 %d 道失效题' % len(dropped)
    path = DEPS['export_doc'].build(qs, p['title'], ans,
                                    subtitle=sub,
                                    order=PAPER_ORDER, compact=True)
    return send_file(path, as_attachment=True,
                     download_name='%s%s.docx' % (p['title'].replace('/', '-'), '（答案）' if ans else ''))


@bp.route('/make/batch/<int:bid>/zip')
def batch_zip(bid):
    ensure()
    b = DEPS['db'].q1('SELECT * FROM make_batches WHERE id=?', (bid,))
    if not b:
        abort(404)
    _own_batch(bid)
    ps = DEPS['db'].qall('SELECT * FROM make_papers WHERE batch_id=? ORDER BY seq', (bid,))
    # 分批下载：整包 5-8 MB，家里宽带往外发慢，分成每 6 份一包，买家可以分开下
    part = _int(request.args.get('part'), 0)
    PER_PART = 6
    if part > 0:
        ps = ps[(part - 1) * PER_PART: part * PER_PART]
        if not ps:
            abort(404)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        added = 0
        for p in ps:
            qs, dropped = _fetch(json.loads(p['question_ids'] or '[]'), report=True)
            if not qs:
                continue
            sub = '%s · 难度 %s · 满分 %s 分' % (
                (b.get('edition') or '北师大版'), p['difficulty'] or '中', '%g' % _score(qs))
            if dropped:
                sub += ' · 已剔除 %d 道失效题' % len(dropped)
            path = DEPS['export_doc'].build(qs, p['title'], False,
                                            subtitle=sub,
                                            order=PAPER_ORDER, compact=True)
            z.write(path, '%02d %s.docx' % (p['seq'], p['title'].replace('/', '-')))
            added += 1
    if not added:
        DEPS['export_doc'].cleanup()
        flash('这一批试卷的题目已全部失效，请重新生成。')
        return redirect(url_for('rk.batch', bid=bid))
    DEPS['export_doc'].cleanup()
    buf.seek(0)
    suffix = ('_第%d包' % part) if part > 0 else '_整套试卷'
    return send_file(buf, as_attachment=True,
                     download_name='%s%s_%s%s.zip' % (b['grade'], b['term'], (b.get('edition') or '北师大版').replace('版', ''), suffix),
                     mimetype='application/zip')


# ---------------- 老师端：发码 ----------------

def _teacher_or_login():
    """老师端鉴权：没登录跳登录页（登录后回本页），登录了但不是老师才拒绝"""
    u = DEPS['current_user']()
    if not u:
        return None, redirect(url_for('login', next=request.path))
    if u['role'] != 'teacher':
        abort(403)
    return u, None


@bp.route('/teacher/users', methods=['GET', 'POST'])
def teacher_users():
    """账号审核：老师确认后，学员不输卡密也能导出试卷；也能停用、删除账号"""
    ensure()
    u, jump = _teacher_or_login()
    if jump:
        return jump
    db = DEPS['db']
    if request.method == 'POST':
        uid = request.form.get('uid', type=int)
        act = request.form.get('act')
        ajax = request.headers.get('X-Requested-With') == 'fetch'
        msg, bad, removed = None, False, False
        if uid and act == 'ok':
            row0 = db.q1('SELECT name, username FROM users WHERE id=?', (uid,))
            db.execute('UPDATE users SET approved=1, approved_at=? WHERE id=?', (now(), uid))
            msg = ('已开通 %s（%s）的导出权限，学员刷新页面就能组卷下载。' % (row0['name'], row0['username'])) if row0 \
                  else '已开通这个账号的导出权限。'
        elif uid and act == 'no':
            db.execute('UPDATE users SET approved=0, approved_at=NULL WHERE id=?', (uid,))
            msg = '已收回这个账号的导出权限。'
        elif uid and act in ('disable', 'enable', 'del'):
            row = db.q1('SELECT id,username,name,role,disabled FROM users WHERE id=?', (uid,))
            if not row:
                msg, bad = '没有这个账号。', True
            elif row['role'] == 'teacher':
                msg, bad = '老师账号不能在审核页停用或删除，避免把自己锁在外面。', True
            elif act == 'disable':
                db.execute('UPDATE users SET disabled=1, disabled_at=? WHERE id=?', (now(), uid))
                msg = '已停用 %s（%s）：立刻踢下线、之后无法登录，成绩和记录都还在，可以随时恢复。' % (
                    row['name'], row['username'])
            elif act == 'enable':
                db.execute('UPDATE users SET disabled=0, disabled_at=NULL WHERE id=?', (uid,))
                msg = '已恢复 %s（%s），现在可以正常登录。' % (row['name'], row['username'])
            elif request.form.get('confirm') != 'yes':
                msg, bad = '删除账号需要再点一次确认。', True
            else:
                _purge_user(db, uid)
                msg, removed = '已删除账号 %s（%s）及其考试、作业、草稿、计划记录。' % (row['name'], row['username']), True
        else:
            msg, bad = '没有这个账号。', True
        wait = db.q1("SELECT COUNT(*) c FROM users WHERE role<>'teacher' AND COALESCE(approved,0)=0")['c']
        if ajax:
            row = db.q1("""SELECT id,username,name,role,grade,created_at,approved,disabled
                           FROM users WHERE id=?""", (uid,)) if uid else None
            return jsonify(ok=0 if bad else 1, msg=msg or '已处理。', removed=removed, wait=wait,
                           status_html=render_template('_user_st.html', r=row) if row else '',
                           ops_html=render_template('_user_ops.html', r=row) if row else '')
        if msg:
            flash(msg)
        return redirect(url_for('rk.teacher_users'))
    kw = (request.args.get('q') or '').strip()
    if kw:
        rows = db.qall("""SELECT id,username,name,role,grade,subjects,created_at,approved,disabled
                          FROM users WHERE username LIKE ? OR name LIKE ?
                          ORDER BY approved, created_at DESC""", ('%' + kw + '%', '%' + kw + '%'))
    else:
        rows = db.qall("""SELECT id,username,name,role,grade,subjects,created_at,approved,disabled
                          FROM users ORDER BY approved, created_at DESC""")
    wait = sum(1 for r in rows if r['role'] != 'teacher' and not (r['approved'] or 0))
    return render_template('teacher_users.html', u=u, rows=rows, kw=kw, wait=wait)


def _purge_user(db, uid):
    """硬删学员账号：连同其考试答卷、作业、组卷草稿、学习计划/排课/记录一起清掉。
    账号审核页只能删学员（老师在路由里已挡），这里再按 id 兜一层。"""
    db.execute('DELETE FROM answers WHERE exam_id IN (SELECT id FROM exams WHERE user_id=?)', (uid,))
    db.execute('DELETE FROM make_papers WHERE batch_id IN (SELECT id FROM make_batches WHERE user_id=?)', (uid,))
    for sql in ('DELETE FROM exams WHERE user_id=?',
                'DELETE FROM homework WHERE student_id=?',
                'DELETE FROM login_events WHERE user_id=?',
                'DELETE FROM make_batches WHERE user_id=?',
                'DELETE FROM paper_drafts WHERE user_id=?',
                'DELETE FROM plan_records WHERE student_id=?',
                'DELETE FROM schedules WHERE student_id=?',
                'DELETE FROM plans WHERE student_id=?'):
        db.execute(sql, (uid,))
    db.execute("DELETE FROM users WHERE id=? AND role<>'teacher'", (uid,))


@bp.route('/teacher/codes', methods=['GET', 'POST'])
def teacher_codes():
    ensure()
    u, jump = _teacher_or_login()
    if jump:
        return jump
    db = DEPS['db']
    if request.method == 'POST':
        n = max(1, min(200, _int(request.form.get('n'), 10)))
        grade = request.form.get('grade') or ''
        quota = max(1, min(5, _int(request.form.get('quota'), 1)))
        batch = request.form.get('batch') or datetime.now().strftime('批%m%d%H%M')
        made = []
        for _ in range(n):
            code = _rand_code()
            db.execute('''INSERT INTO redeem_codes(code,code_key,grade,quota,status,batch,created_at)
                          VALUES(?,?,?,?,'unused',?,?)''',
                       (code, code_key(code), grade, quota, batch, now()))
            made.append(code)
        _log_codes([db.q1('SELECT * FROM redeem_codes WHERE code=?', (c,)) for c in made], '新发')
        flash('已生成 %d 个卡券码（批次 %s），已记入 data/卡密流水.csv。' % (n, batch))
        return redirect(url_for('rk.teacher_codes', made=','.join(made), batch=batch))
    # 搜索 + 分页：码发多了老师要能一眼找到某一个
    q = (request.args.get('q') or '').strip()
    page = max(1, _int(request.args.get('p'), 1))
    PER = 50
    where, args = '', []
    if q:
        k = code_key(q)
        where = ("WHERE code_key LIKE ? OR code LIKE ? OR batch LIKE ? "
                 "OR REPLACE(REPLACE(COALESCE(barcode,''),' ',''),'-','') LIKE ?")
        args = [k + '%', '%' + q + '%', '%' + q + '%', k + '%']
    total = (db.q1('SELECT COUNT(*) n FROM redeem_codes ' + where, tuple(args)) or {}).get('n') or 0
    pages = max(1, (total + PER - 1) // PER)
    page = min(page, pages)
    rows = db.qall('SELECT * FROM redeem_codes ' + where +
                   ' ORDER BY id DESC LIMIT ? OFFSET ?', tuple(args) + (PER, (page - 1) * PER))
    made = [x for x in (request.args.get('made') or '').split(',') if x]
    return render_template('teacher_codes.html', u=u, made=made, batch=request.args.get('batch') or '',
                           rows=rows, stat=_code_stat(), q=q, page=page, pages=pages, total=total)


@bp.route('/teacher/codes/op', methods=['POST'])
def teacher_codes_op():
    """卡密售后：重置（买家说组错了，把次数退回去）/ 作废（泄漏退款）/ 恢复"""
    ensure()
    u, jump = _teacher_or_login()
    if jump:
        return jump
    act = request.form.get('action') or ''
    one = (request.form.get('code') or '').strip()
    many = request.form.get('codes') or ''
    if act not in ('reset', 'void', 'restore'):
        flash('未知操作')
        return redirect(url_for('rk.teacher_codes'))
    keys = [code_key(x) for x in re.split(r'[\s,，;；、\t\r\n|]+', (one + '\n' + many).strip()) if code_key(x)]
    # 卡券码本身就是「6979 0590 8531」这种带空格的写法，先按整行认，整行查不到再把行内拆开
    raw_lines = [x.strip() for x in re.split(r'[\r\n;；]+', (one + '\n' + many).strip()) if x.strip()]
    fixed = []
    for line in raw_lines:
        whole = code_key(line)
        hit = whole and (DEPS['db'].q1('SELECT id FROM redeem_codes WHERE code_key=?', (whole,))
                         or DEPS['db'].q1('SELECT id FROM redeem_codes WHERE code=?', (line,)))
        if hit:
            fixed.append(whole)
        else:
            fixed.extend([code_key(x) for x in re.split(r'[\s,，、\t|]+', line) if len(code_key(x)) >= 8])
    keys = fixed or keys
    if not keys:
        flash('没有可操作的卡券码')
        return redirect(url_for('rk.teacher_codes'))
    db = DEPS['db']
    done, missed, touched = 0, [], []
    for k in keys:
        c = db.q1('SELECT * FROM redeem_codes WHERE code_key=?', (k,))
        if not c:
            c = db.q1('SELECT * FROM redeem_codes WHERE code=?', (k,))
        if not c:
            missed.append(k)
            continue
        if act == 'reset':
            db.execute("UPDATE redeem_codes SET used=0,status='unused',used_at=NULL WHERE id=?", (c['id'],))
            tag = '重置次数'
        elif act == 'void':
            db.execute("UPDATE redeem_codes SET status='void' WHERE id=?", (c['id'],))
            tag = '作废'
        else:
            st = 'unused' if (c['used'] or 0) < (c['quota'] or 1) else 'used'
            db.execute('UPDATE redeem_codes SET status=? WHERE id=?', (st, c['id']))
            tag = '恢复'
        done += 1
        touched.append(dict(c, status=tag))
    if touched:
        _log_codes(touched, touched[0]['status'])
    msg = '已%s %d 个卡密' % ({'reset': '重置', 'void': '作废', 'restore': '恢复'}[act], done)
    if missed:
        msg += '；%d 个没找到：%s' % (len(missed), '、'.join(missed[:3]))
    flash(msg)
    return redirect(url_for('rk.teacher_codes'))


def _log_codes(rows, tag=''):
    """把码值追加到 data/卡密流水.csv：表被误删也能从这份流水里把码找回来。
    这是最后一道保险，任何发码/导入都要经过这里。"""
    rows = [r for r in rows if r]
    if not rows:
        return
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', '卡密流水.csv')
    new = not os.path.exists(path)
    try:
        with open(path, 'a', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            if new:
                w.writerow(['记录时间', '卡券码', '条形码', '绑定年级', '可生成套数', '批次', '来源'])
            for r in rows:
                w.writerow([now(), r['code'], r.get('barcode') or '', r.get('grade') or '不限',
                            r.get('quota') or 1, r.get('batch') or '', tag])
    except Exception as e:
        try:
            __import__('sys').stderr.write('[卡密流水写入失败] %s\n' % e)
        except Exception:
            pass


def _code_stat():
    db = DEPS['db']
    return db.q1('''SELECT COUNT(*) total,
                    SUM(CASE WHEN status='unused' THEN 1 ELSE 0 END) unused,
                    SUM(CASE WHEN status='used' THEN 1 ELSE 0 END) used,
                    SUM(CASE WHEN status='void' THEN 1 ELSE 0 END) void
                    FROM redeem_codes''')


_CODE12 = re.compile(r'(?<!\d)(\d{4})[\s\-]?(\d{4})[\s\-]?(\d{4})(?!\d)')


def _parse_pairs(txt):
    """把粘贴的清单解析成 [(卡券码, 条形码)]：
    一行可以只给卡券码（6979 0590 8531），也可以「卡券码 + 条形码」或「条形码 + 卡券码」，
    顺序无关，8 位以上的长数字串认作条形码。"""
    out = []
    for line in (txt or '').splitlines():
        line = line.strip()
        if not line:
            continue
        codes, rest = [], line
        for m in reversed(list(_CODE12.finditer(line))):
            codes.append(''.join(m.groups()))
            rest = rest[:m.start()] + ' ' + rest[m.end():]
        codes.reverse()
        bars = [k for k in (code_key(x) for x in re.split(r'[\s,，;；、\t|]+', rest)) if len(k) >= 8]
        if not codes:
            if not bars:
                continue
            bars.sort(key=len, reverse=True)
            codes = [bars.pop(0)]
        bar = bars[0] if bars else ''
        for i, c in enumerate(codes):
            out.append((c, bar if i == 0 else ''))
    return out


@bp.route('/teacher/codes/import', methods=['POST'])
def teacher_codes_import():
    """把拼多多后台「查看卡券」里已发出的码粘进来，支持三种写法：
       ① 一行一个卡券码：6979 0590 8531
       ② 一行「卡券码 + 条形码」：6979 0590 8531  202312031234567890
       ③ 一行「条形码 + 卡券码」：顺序无关，自动认哪个是 12 位卡券码
    入库后买家输卡券码或条形码都能进。"""
    ensure()
    u, jump = _teacher_or_login()
    if jump:
        return jump
    db = DEPS['db']
    txt = request.form.get('codes') or ''
    quota = max(1, min(5, _int(request.form.get('quota'), 1)))
    batch = request.form.get('batch') or datetime.now().strftime('PDD%m%d%H%M')

    records = _parse_pairs(txt)          # (卡券码, 条形码)

    seen, add, dup, nbar = set(), 0, 0, 0
    for c, bar in records:
        if c in seen:
            dup += 1
            continue
        seen.add(c)
        if db.q1('SELECT id FROM redeem_codes WHERE code_key=?', (c,)):
            dup += 1
            continue
        code = _fmt(c) if (len(c) == 12 and c.isdigit()) else c
        db.execute('''INSERT INTO redeem_codes(code,code_key,barcode,grade,quota,status,batch,note,created_at)
                      VALUES(?,?,?,'',?,'unused',?,'拼多多导入',?)''',
                   (code, c, bar or None, quota, batch, now()))
        add += 1
        if bar:
            nbar += 1
    _log_codes([db.q1('SELECT * FROM redeem_codes WHERE code_key=?', (c2,)) for c2 in seen], '导入')
    flash('导入 %d 个卡券码%s%s（批次 %s）' % (
        add, ('，其中 %d 个带条形码' % nbar) if nbar else '',
        ('，跳过重复 %d 个' % dup) if dup else '', batch))
    return redirect(url_for('rk.teacher_codes'))


@bp.route('/teacher/codes/bind', methods=['POST'])
def teacher_codes_bind():
    """把拼多多订单条码批量绑到验证码上：每行「条码,验证码」或「验证码 条码」"""
    ensure()
    u, jump = _teacher_or_login()
    if jump:
        return jump
    db = DEPS['db']
    txt = request.form.get('pairs') or ''
    ok, bad = 0, []
    for c, bar in _parse_pairs(txt):
        row = _code_row(c)
        if not row or not bar:
            bad.append(c + ('' if not row else '（缺条形码）'))
            continue
        db.execute('UPDATE redeem_codes SET barcode=? WHERE id=?', (bar, row['id']))
        ok += 1
    flash('已绑定 %d 个条码%s' % (ok, ('；未匹配 %d 行：%s' % (len(bad), ' / '.join(bad[:3]))) if bad else ''))
    return redirect(url_for('rk.teacher_codes'))


@bp.route('/teacher/codes.csv')
def teacher_codes_csv():
    ensure()
    u, jump = _teacher_or_login()
    if jump:
        return jump
    rows = DEPS['db'].qall('SELECT * FROM redeem_codes ORDER BY id DESC')
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['卡券码', '条形码', '绑定年级', '可生成套数', '已用', '状态', '批次', '创建时间', '使用时间', '备注'])
    for r in rows:
        w.writerow([r['code'], r.get('barcode') or '', r['grade'] or '不限', r['quota'], r['used'],
                    {'unused': '未用', 'void': '作废'}.get(r['status'], '已用'), r['batch'],
                    r['created_at'], r['used_at'] or '', r['note'] or ''])
    return Response('\ufeff' + buf.getvalue(), mimetype='text/csv; charset=utf-8',
                    headers={'Content-Disposition': 'attachment; filename=redeem_codes.csv'})
