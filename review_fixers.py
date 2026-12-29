# -*- coding: utf-8 -*-
"""检查界面的「修正候选」生成器。

每个病害一条函数，输入一行题目（dict），输出：
    {'fields': {...要写的字段...}, 'note': '为什么这么改', 'safe': True/False}

约定：
- safe=True  机器判断有把握，老师点「同意」即入库；
- safe=False 只是给一个方向（比如建议出池），页面上会写明「需人工确认」。
- 绝不在这里写库。写库只在 app.py 的 /qc/review/apply 一处发生，便于统一备份与回滚。
"""
import re
import json
import os
import sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

TAG = re.compile(u'【知识点】|【考点】|【分析】|【解答】|【详解】|【点睛】|【难度】|【专题】|【 标注】|【标注】')
FOOT = re.compile(u'（解析版）|（学生版）|（含答案）')
CONCL = re.compile(u'答\\s*[：:]|故答案为|答案是')
SPLIT = re.compile(u'[。；;！？!?\\n．.]')
IMG = re.compile(u'【IMG:([^】]*)】')

NOTICE = [re.compile(p) for p in (
    u'^\\s*\\d?[．.、]?\\s*答卷前.*$', u'^\\s*\\d?[．.、]?\\s*答题前.*条形码.*$',
    u'^\\s*\\d?[．.、]?\\s*答题前.*答题卡.*$', u'^.*回答第[Ⅰ1一]卷时.*涂黑.*$',
    u'^.*回答选择题时.*涂黑.*$', u'^.*答选择题时.*涂黑.*$', u'^.*选出每小题答案后.*涂黑.*$',
    u'^\\s*非选择题.*作答.*$', u'^\\s*第[Ⅰ1一]卷必须用.*$', u'^.*请在各题目的答题区域内作答.*$',
    u'^.*请按题号顺序.*答题区域.*$', u'^.*超出.{0,8}答题区.{0,8}(书写|作答)?的答案无效.*$',
    u'^.*超出黑色矩形边框.{0,12}无效.*$', u'^\\s*使用答题纸时.*$',
    u'^\\s*所有试题的答案均填写在题卡上.*$', u'^.*答案写在(试卷|试题卷|题卷)上无效.*$',
    u'^\\s*作答选考题时.*$', u'^\\s*(密封线|装订线|此卷只装订).*$',
    u'^\\s*非\\s*答\\s*题\\s*区.*$', u'^\\s*请保持条形码.*$')]
QWORD = re.compile(u'（[1-9]）|\\([1-9]\\)|[①②③④⑤⑥]|\\?|？|∠|求[证解]|证明|计算|如图|下列|已知')


def _meat(s):
    return len(re.sub(u'\\s', '', IMG.sub('', s or '')))


def _is_notice(line):
    core = (line or '').strip()
    if not core or QWORD.search(core):
        return False
    for p in NOTICE:
        m = p.match(core)
        if m and len(m.group(0)) >= len(core) * 0.85:
            return True
    return False


# ---------- R02 答案混解析 ----------
def r02(ans, ana):
    a = (ans or '').strip()
    if not a:
        return {'fields': {}, 'note': '答案本来为空，不属于 R02', 'safe': False}
    lines = a.split('\n')
    # 尾巴全是标签行 → 截尾
    idx = None
    for i, l in enumerate(lines):
        if TAG.search(l) or FOOT.search(l):
            idx = i
            break
    if idx is not None and all(TAG.search(l) or FOOT.search(l) or not re.sub(u'\\s', '', l)
                               for l in lines[idx:] if l.strip()):
        head = '\n'.join(lines[:idx]).strip()
        if _meat(head) >= 1:
            return {'fields': {'answer': head}, 'note': '答案尾部是【知识点】等标签行，整块截掉', 'safe': True}
        else:
            return {'fields': {'answer': '', 'analysis': ((ana or '') + '\n' + a).strip(),
                               'has_answer': 0, 'pickable': 0},
                    'note': '答案就是标签、没有真答案：清空答案并入解析，出池', 'safe': True}
    # 有明确结论 → 截到结论处
    m = CONCL.search(a)
    if m and m.start() > 8:
        head = a[:m.start()].strip()
        if _meat(head) >= 2:
            return {'fields': {'answer': head}, 'note': '答案里夹着整段推理，截到「答：/故答案为」之前', 'safe': False}
    return {'fields': {'pickable': 0}, 'note': '答案无法安全截断（可能是整段过程或选项串行），建议出池', 'safe': False}


# ---------- R03 题型判错 ----------
def r03(q):
    qt = q.get('qtype')
    if qt in ('fill', 'judge'):
        return {'fields': {'qtype': 'solve'},
                'note': '题干没有填空位、答案是解题过程，fill 自动判分永远判错；改 solve 由老师判', 'safe': True}
    return {'fields': {}, 'note': '题型已经是 %s，无需改' % qt, 'safe': False}


# ---------- R04 解析句级重复 ----------
def r04(ana):
    t = (ana or '')
    if len(t) < 40:
        return {'fields': {}, 'note': '解析太短，不处理', 'safe': False}
    parts = SPLIT.split(t)
    seen, out = set(), []
    drop = 0
    for s in parts:
        key = s.strip()
        if len(key) >= 12 and key in seen:
            drop += 1
            continue
        if len(key) >= 12:
            seen.add(key)
        out.append(s)
    if not drop:
        return {'fields': {}, 'note': '没找到重复句', 'safe': False}
    # 用原分隔符拼回（SPLIT 捕获的是标点，split 后丢标点，这里按句号重连）
    joined = u'。'.join(x.rstrip(u'。；;！？!?．. ') for x in out if x.strip())
    return {'fields': {'analysis': joined}, 'note': '删掉重复的长句 %d 处（保留首次）' % drop, 'safe': True}


# ---------- R05 题干混须知 ----------
def r05(stem, pickable):
    lines = (stem or '').split('\n')
    keep, nd = [], 0
    for l in lines:
        if _is_notice(l):
            nd += 1
        else:
            keep.append(l)
    if not nd:
        return {'fields': {}, 'note': '没有整行须知可删', 'safe': False}
    new = '\n'.join(keep).strip()
    if _meat(new) < 12:
        return {'fields': {'pickable': 0},
                'note': '删掉 %d 行须知后题干已无内容，建议出池（答案/解析若有另存）' % nd, 'safe': True}
    return {'fields': {'stem': new}, 'note': '删掉 %d 行卷首/页脚须知，题干其余不动' % nd, 'safe': True}


# ---------- R06 题干图含答案 ----------
def r06(q):
    stem = q.get('stem') or ''
    imgs = IMG.findall(stem)
    if not imgs:
        return {'fields': {}, 'note': '题干没有图', 'safe': False}
    return {'fields': {}, 'note': '题干含 %d 张图，其中可能有答案：需在图上点选要摘的那张，或整卷重解析' % len(imgs),
            'safe': False}


# ---------- R07 选择题丢选项（尾部只剩括号，答案却是 A/B/C/D） ----------
OPT_MARK = re.compile(u'(?:^|[\\s\\u3000\\n])([A-D])[．.、]')


def _cut_opts(stem):
    """从题干里把「A． … B． … C． … D． …」切出来。切不干净返回 None。"""
    s = stem or ''
    pos = [(m.start(), m.end(), m.group(1)) for m in OPT_MARK.finditer(s)]
    if len(pos) < 4:
        return None
    seq, last = [], None
    for st, en, ch in pos:
        if last is None or ord(ch) == ord(last) + 1:
            seq.append((st, en, ch))
            last = ch
        elif ch == 'A':
            seq, last = [(st, en, ch)], ch
        if len(seq) == 4:
            break
    if len(seq) < 4:
        return None
    head = s[:seq[0][0]].rstrip()
    opts = []
    for i in range(4):
        st = seq[i][1]
        en = seq[i + 1][0] if i < 3 else len(s)
        body = re.sub(u'\\s+', ' ', s[st:en]).strip()
        if not body:
            return None
        opts.append(body)
    return head, opts


def _opts_sane(opts):
    """四个选项是否像样：非空、不过长、不夹下一题、不是公式图残渣。"""
    if not opts or len(opts) != 4:
        return False
    for o in opts:
        o = (o or '').strip()
        if not o or len(o) > 90:
            return False
        if re.search(u'填空|题型|故选|【答案】|解析|答案[:：]', o):
            return False
        if re.search(u'(?<![0-9])[0-9]{1,3}[．.]', o):   # 把下一题的题号粘进来了
            return False
        if not re.search(u'[\\u4e00-\\u9fa5]', o) and len(re.findall(u'[A-Za-z]', o)) >= 6:
            return False                                # 分式/根式被拆成字母乱码
    return True


def r07(q):
    stem = q.get('stem') or ''
    # 拦三类别补错的：题干开头是上一题的 B/C/D 选项、题干混着上一题尾巴、判断题被当选择题抓进来
    if re.match(u'^\\s*[BCD][．.、]\\s*\\S', stem):
        return {'fields': {},
                'note': '题干开头是上一道题的 B/C/D 选项——这题把上一题的选项一起吃进来了。'
                        '光补选项救不了，得先清题干（建议整卷重解析，或点「手工改」）',
                'safe': False}
    if re.search(u'打\\s*[“"”]?√|打\\s*[“"”]?×', stem) or len(re.findall(u'[√×]', stem)) >= 2 \
            or re.search(u'判断.{0,8}(对错|正误|正确与否)', stem):
        return {'fields': {},
                'note': '这题其实是判断题/填空题（题干里一串「()」＋打√打×），只是答案碰巧是 B。'
                        '按选择题补选项会把选项写到判断题上，先别动，点「手工改」改题型',
                'safe': False}
    co = _cut_opts(stem)
    if co:
        head, opts = co
        if _meat(head) >= 6 and _opts_sane(opts):
            return {'fields': {'stem': head, 'options': json.dumps(opts, ensure_ascii=False)},
                    'note': '选项 A–D 其实串在题干里，切出来复位到 options，题干只留题干',
                    'safe': True}
    # 题干里切不出，就去原卷文本层抄——很多卷的选项本来是文字，只是解析时没抓
    try:
        import review_kit
        r = review_kit.options_from_pdf(q)
    except Exception as e:
        r = {'options': None, 'why': '取原卷失败：%s' % e}
    if r.get('options'):
        return {'fields': {'options': json.dumps(r['options'], ensure_ascii=False)},
                'note': '选项在原卷上是文字，解析时漏抓了。这四项是从原卷第 %s 页抄回来的，'
                        '题干不用动' % r.get('page', 1),
                'safe': True}
    return {'fields': {'pickable': 0},
            'note': '卷面 A–D 补不回文字（%s）。这题的选项在原卷上是图（实验装置/电路/几何图）'
                    '或公式图，只能裁图或整卷重解析；直接出池会丢一道原本能救的题，出池前请看一眼右栏原卷'
                    % (r.get('why') or '未知'),
            'safe': False}


# ---------- R08 坏选项 ----------
def r08(q):
    raw = q.get('options') or ''
    try:
        opts = json.loads(raw) if raw else []
    except Exception:
        opts = []
    if not isinstance(opts, list):
        opts = []
    good = [o for o in opts if (o or '').strip()]
    if len(good) >= 2:
        return {'fields': {}, 'note': '选项 JSON 还能解析出 %d 项，问题可能在标签错位' % len(good), 'safe': False}
    return {'fields': {'pickable': 0}, 'note': '选项不足 2 项（或 JSON 塌缩），建议出池或整卷重解析', 'safe': False}


# ---------- 统一入口 ----------
def build(code, q):
    """按病害码产出候选修正。q 是 dict（含 id/stem/options/answer/analysis/qtype/pickable...）"""
    code = (code or '').upper()
    if code == 'R01':
        return {'fields': {'pickable': 0},
                'note': '题干出现「1 1 1 1」这类上下标碎片；几何重建未达生产标准，建议出池或转人工', 'safe': False}
    if code == 'R02':
        return r02(q.get('answer'), q.get('analysis'))
    if code == 'R03':
        return r03(q)
    if code == 'R04':
        return r04(q.get('analysis'))
    if code == 'R05':
        return r05(q.get('stem'), q.get('pickable'))
    if code == 'R06':
        return r06(q)
    if code == 'R07':
        return r07(q)
    if code == 'R08':
        return r08(q)
    return {'fields': {}, 'note': '这个病害码还没有自动修正器', 'safe': False}


# ---------- 写库后的复核（同意时用） ----------
def still_bad(code, q):
    """改完之后，按同类判据再看一遍：还坏就是没修好，不该显示「已修复」。"""
    import issue_scan as IS
    code = (code or '').upper()
    try:
        if code == 'R02':
            return IS.py_r02_hold(q.get('stem'), q.get('answer'), q.get('analysis'))
        if code == 'R03':
            return IS.py_r03_exact(q.get('stem'), q.get('answer'), q.get('analysis'))
        if code == 'R04':
            return IS.py_ana_dup(q.get('stem'), q.get('answer'), q.get('analysis'))
        if code == 'R05':
            return IS.py_notice_line(q.get('stem'), q.get('answer'), q.get('analysis'))
        if code == 'R07':
            # 补回选项后这题就合规了；判据本身只看题干/答案，得先看 options 有没有落地
            try:
                opts = json.loads(q.get('options') or '[]')
            except Exception:
                opts = []
            if isinstance(opts, list) and len([o for o in opts if (o or '').strip()]) >= 2:
                return False
            if q.get('pickable') == 0:
                return False
            return IS.py_r07_tail(q.get('stem'), q.get('answer'), q.get('analysis'))
        if code == 'R08':
            return bool(q.get('opts_bad'))
    except Exception:
        return None
    return None
