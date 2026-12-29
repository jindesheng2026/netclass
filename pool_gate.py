# -*- coding: utf-8 -*-
"""组卷闸门唯一口径（纯函数 + SQL 片段，不依赖 Flask/数据库连接）。

所有组卷入口（/practice/build、换题、确认、导出、卡密组卷）都从这里取条件：
  · q.pickable=1（历史物化）且实时满足当前 pick_rules.cond
  · q.has_answer=1
  · 无 active quality_flags（sev>=1，含 sev=2 warn）
  · 不在 manual_block / active pool_block
  · 资源非 internal_only / dup_of
  · 答案非纯图、非占位（见解析/见详解/详见解析/略…）
  · 题干/选项无页码页脚残留
  · 填空题不夹带 (1)(2) 多小问；解答题题干不含填空线；选择题答案合法
  · 题干不含分卷/大题标题泄漏

用法：
  SQL：pool_gate.draw_where(q_alias, r_alias, ...) 返回条件列表，调用方拼 AND。
  Python 兜底：pool_gate.question_ok(q) / pool_gate.content_ok(q)。
  pickable 回填：tools/rebuild_pickable.py 同时校验 pick_rules.cond 与 content_ok。
"""
import json
import re

# 占位答案：与 pick_rules 的答案闸保持一致，并补齐历史漏掉的「见详解/详见解析」
PLACEHOLDER_ANSWERS = {
    '略', '见解析', '答案略', '无', '/', '见详解', '详见解析',
    '详见详解', '答案见解析', '解析见答案', '见答案', '见解答', '-', '—', '--',
    '\\', '无答案',
}
PLACEHOLDER_RE = re.compile(r'(?:详见|见)\s*(?:解析|详解|解答)|详见答案|答案见解析|解析见答案')
IMG_RE = re.compile(r'【IMG:([^】]+)】')
MEANINGFUL_RE = re.compile(r'[A-Za-z0-9\u4e00-\u9fff]')

# 页脚/页码残留（避免误杀正文里的「课本第39页」：只认共N页、带空格/符号的「第 N 页」、以及选项尾坠页）
FOOTER_FULL_RE = re.compile(r'第\s*[0-9一二三四五六七八九十]*\s*页\s*[，,]?\s*共\s*[0-9]*\s*页')
PAGE_INLINE_RE = re.compile(r'第\s*[^\u4e00-\u9fa5\d]{1,4}\s*\d+\s*页')
PAGE_TOTAL_RE = re.compile(r'共\s*\d+\s*页')
OPTION_PAGE_RE = re.compile(r'^\s*\d{1,3}\s*页\s*$|\s+\d{1,3}\s*页\s*$')
HEADER_PATS = (
    re.compile(r'(?:^|\n)\s*(?:绝密|机密|秘密)\s*[★☆*]?\s*(?:启用前|试卷)?', re.M),
    re.compile(r'(?:^|\n)\s*(?:注意事项|考生注意|考生须知)\s*[:：]?', re.M),
    re.compile(r'(?:^|\n)\s*(?:姓名|班级|考号|学号|座位号|准考证号)\s*[:：]', re.M),
    re.compile(r'(?:^|\n)\s*(?:考试时间|测试范围|考试范围|满分|命题人|审核人|试卷说明|答题时间)\s*[:：]', re.M),
    re.compile(r'(?:^|\n)\s*本(?:试)?卷共\s*\d+\s*(?:小?题|页|分)', re.M),
    re.compile(r'(?:^|\n)\s*20\d{2}\s*[-—~至]\s*20\d{2}\s*学年', re.M),
)
PAGE_BARE_RE = re.compile(r'第\s*\d{1,4}\s*页')

FILL_SUBPART1_RE = re.compile(r'[（(]\s*[1１]\s*[)）]')
FILL_SUBPART2_RE = re.compile(r'[（(]\s*[2２]\s*[)）]')
SOLVE_BLANK_RE = re.compile(r'_{3,}|＿{2,}|[（(]\s*[）)]')
SPLIT_MARK_RE = re.compile(
    r'第\s*[ⅠⅡⅢⅣIV一二三四五六七八九十\d]+\s*卷'
    r'|(?:^|\n)\s*[一二三四五六七八九十]+\s*[、．.]\s*'
    r'(?:选择题|单选题|多选题|填空题|判断题|计算题|解答题|应用题|综合题)'
    r'|分卷\s*[一二三四五六七八九十\d]*')
SECTION_MARK_RE = re.compile(
    r'【\s*(?:详解|解析|分析|解答|点睛|考点|点评|小题详解|答案)\s*】'
    r'|(?:^|\n)\s*(?:答案|解析|详解)\s*[:：]', re.M)
# 下一题标记：只认「行首题号 + 常见题干开头」，避免误伤材料里的编号列表
NEXT_Q_RE = re.compile(
    r'\n\s*(\d{1,3})\s*[．.、]\s*(?='
    r'计算|求|已知|如图|下列|解|化简|若|一个|某|小|阅读|请|在|关于|'
    r'下列说法|下列各|选择题|填空题|解答题|判断|选择|填空)')

_FW_LETTERS = str.maketrans('ＡＢＣＤＥ', 'ABCDE')


def _s(v):
    return '' if v is None else str(v)


def answer_is_placeholder(answer):
    """答案是否是占位词（见解析/略/详见解析/见详解等）。"""
    s = _s(answer)
    if not s.strip():
        return False
    key = re.sub(r'\s+', '', s).strip('。.；;，,')
    if key in PLACEHOLDER_ANSWERS:
        return True
    return bool(PLACEHOLDER_RE.search(key))


def answer_is_image_only(answer):
    """答案是否只有公式图片/图片+标点，剥掉【IMG:】后没有实际文字/数字。"""
    s = _s(answer)
    if '【IMG:' not in s and '【FIG:' not in s:
        return False
    rest = re.sub(r'【(?:IMG|FIG):[^】]+】', '', s)
    rest = re.sub(r'[\s\u3000，,。.、；;：:！!？?（）()\[\]【】\-—…/]+', '', rest)
    return not rest or not MEANINGFUL_RE.search(rest)


def choice_answer_problem(qtype, answer, has_answer=None):
    """choice/multi/judge 答案形态校验，返回问题说明或 None。"""
    t = (qtype or '').strip()
    ans = _s(answer).strip()
    if t not in ('choice', 'multi', 'judge'):
        return None
    if not ans:
        if has_answer in (0, '0', False):
            return None
        return '答案为空'
    if t == 'judge':
        u = ans.upper()
        ok = {'对', '错', '正确', '错误', '√', '×', 'T', 'F', 'TRUE', 'FALSE', '是', '否'}
        if u not in ok:
            return '判断题答案异常：%s' % ans[:20]
        return None
    # 选择/多选：只认 A-E 字母；多选允许逗号/顿号/空白分隔，但不许重复
    compact = re.sub(r'[\s\u3000,，、;；]+', '', ans.upper().translate(_FW_LETTERS))
    letters = re.findall(r'[A-E]', compact)
    residual = re.sub(r'[A-E]', '', compact)
    if residual:
        return '%s答案含非选项字符：%s' % ('选择' if t == 'choice' else '多选', ans[:20])
    if t == 'choice':
        if len(letters) != 1:
            return '单选题答案不是单个字母：%s' % ans[:20]
        return None
    if not (1 <= len(letters) <= 5):
        return '多选题答案字母数量异常：%s' % ans[:20]
    if len(set(letters)) != len(letters):
        return '多选题答案有重复字母：%s' % ans[:20]
    return None


def page_footer_problem(stem, options=''):
    """题干/选项是否混入页码页脚。返回问题说明或 None。"""
    s = _s(stem)
    if s:
        m = FOOTER_FULL_RE.search(s)
        if m:
            return '题干混入页脚：%s' % m.group(0)[:24]
        m = PAGE_INLINE_RE.search(s)
        if not m:
            # 裸「第2页」只在行首/空白/标点后拦，避开正文「课本第39页」
            for cand in PAGE_BARE_RE.finditer(s):
                i = cand.start()
                if i == 0 or s[i - 1] in ' \t\r\n\u3000，,。；;：:（(【[、!?！？':
                    m = cand
                    break
        if m:
            return '题干混入页码：%s' % m.group(0)[:24]
        m = PAGE_TOTAL_RE.search(s)
        if m:
            return '题干混入总页数：%s' % m.group(0)[:24]
        for pat in HEADER_PATS:
            m = pat.search(s)
            if m:
                return '题干混入试卷头：%s' % m.group(0).strip()[:24]
        # 整题只剩页码/页脚（与 qa.R13 同口径，draw gate 兜底）
        if re.search(r'第\s*\d+\s*页', s):
            core = re.sub(r'【IMG:[^】]+】', '', s)
            core = re.sub(r'第\s*\d+\s*页\s*[，,]?\s*共\s*\d+\s*页[0-9 ]*', '', core)
            core = re.sub(r'[\s，,。、：:．.\-—_/／（）()]+', '', core)
            if len(core) <= 8:
                return '题干只剩页码/页脚'
    opts = _s(options).strip()
    if opts and opts not in ('[]', 'null'):
        try:
            arr = json.loads(opts)
        except Exception:
            arr = [opts] if '页' in opts else []
        if isinstance(arr, list):
            for i, o in enumerate(arr):
                os_ = _s(o)
                if OPTION_PAGE_RE.search(os_):
                    return '第 %s 个选项尾部混入页码：%s' % (chr(65 + i), os_[:24])
    return None


def content_problems(q, subject=None):
    """题面/答案内容层的质量问题（不含 pickable/has_answer/flag 等库状态）。"""
    out = []
    q = q or {}
    subj = subject or q.get('_subject') or q.get('subject') or ''
    qtype = (q.get('qtype') or '').strip()
    stem = _s(q.get('stem'))
    options = _s(q.get('options'))
    answer = _s(q.get('answer'))
    if qtype not in ('choice', 'fill', 'judge', 'solve', 'multi'):
        out.append('题型异常：%s' % (qtype or '空'))
    if answer_is_placeholder(answer):
        out.append('占位答案：%s' % answer.strip()[:24])
    elif answer_is_image_only(answer):
        out.append('答案纯图片：%s' % answer.strip()[:24])
    else:
        ap = choice_answer_problem(qtype, answer, q.get('has_answer'))
        if ap:
            out.append(ap)
    pf = page_footer_problem(stem, options)
    if pf:
        out.append(pf)
    if qtype == 'fill':
        for fld, txt in (('题干', stem), ('答案', answer)):
            if FILL_SUBPART1_RE.search(txt) and FILL_SUBPART2_RE.search(txt):
                out.append('填空题%s含 (1)(2) 多小问' % fld)
                break
    if qtype == 'solve' and SOLVE_BLANK_RE.search(stem):
        out.append('解答题题干含填空线')
    if stem:
        m = SPLIT_MARK_RE.search(stem) or SECTION_MARK_RE.search(stem)
        if m:
            out.append('题干混入下一题/分卷标记：%s' % m.group(0).strip()[:24])
        else:
            m = NEXT_Q_RE.search(stem)
            if m and not re.search(r'语文|英语', subj) and str(m.group(1)) != str(q.get('seq')):
                out.append('题干混入下一题/分卷标记：%s' % m.group(0).strip()[:24])
    return out


def content_ok(q, subject=None):
    return not content_problems(q, subject=subject)


def question_problems(q, subject=None):
    """完整抽题闸门（Python 侧）。q 应含 questions/resources 常用字段。"""
    out = []
    q = q or {}
    if 'pickable' in q and q.get('pickable') != 1:
        out.append('不在组卷池(pickable!=1)')
    if 'has_answer' in q and q.get('has_answer') != 1:
        out.append('无答案(has_answer!=1)')
    if not _s(q.get('answer')).strip():
        out.append('答案为空')
    if q.get('manual_block') or q.get('_manual'):
        out.append('人工出池名单(manual_block)')
    if q.get('pool_block') or q.get('_blocked'):
        out.append('卷级组卷闸(pool_block)')
    if q.get('_flagged') or q.get('has_active_flag'):
        out.append('有 active 质检旗标(sev>=1)')
    if q.get('internal_only') and q.get('internal_only') not in (0, '0'):
        out.append('内部资料')
    if _s(q.get('dup_of')).strip():
        out.append('重复卷')
    out.extend(content_problems(q, subject=subject))
    return out


def question_ok(q, subject=None):
    return not question_problems(q, subject=subject)


def draw_sql_light(q='q', r='r', subject_expr=None, stages=None,
                   include_answer=True, qscore=False):
    """轻量 SQL 闸门：不拼超长 pick_rules.cond，用于大范围扫描时先过滤；
    选中题再用 draw_where（含完整 pick_rules.cond）或 question_ok 复核。"""
    conds = [
        "%s.pickable=1" % q,
        "COALESCE(%s.internal_only,0)=0" % r,
        "COALESCE(trim(%s.dup_of),'')=''" % r,
        "NOT EXISTS (SELECT 1 FROM manual_block mb WHERE mb.qid=%s.id)" % q,
        "NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=%s.id AND COALESCE(pb.active,1)=1)" % r,
        "NOT EXISTS (SELECT 1 FROM quality_flags qf WHERE qf.qid=%s.id AND qf.active=1 AND COALESCE(qf.sev,0)>=1)" % q,
    ]
    if include_answer:
        conds.append("%s.has_answer=1" % q)
    if subject_expr:
        conds.append("COALESCE(trim(%s),'')<>''" % subject_expr)
    if stages:
        import pick_rules
        sw = pick_rules.stage_where(stages, r)
        if sw:
            conds.append(sw)
    if qscore:
        conds.append(
            "COALESCE((SELECT score FROM question_quality WHERE qid=%s.id),60)>=60" % q)
    return conds


def draw_where(q='q', r='r', subject_expr=None, stages=None,
               include_answer=True, qscore=False):
    """返回完整实时抽题闸门的 SQL 条件列表（轻量条件 + 现行 pick_rules.cond）。"""
    conds = draw_sql_light(q, r, subject_expr=subject_expr, stages=stages,
                           include_answer=include_answer, qscore=qscore)
    import pick_rules
    conds.append("(%s)" % pick_rules.cond(q, subject_expr or (r + '.subject')))
    return conds
