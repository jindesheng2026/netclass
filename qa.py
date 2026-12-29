# -*- coding: utf-8 -*-
r"""qa.py —— 质检深模块（判据一个家、判哪些跑查注册表、写库只走一处）

接口（就这四个，加上单题判据与播种）：
  audit(conn, rid, gate=True, families=("Q","R")) -> Findings   纯读，不写库
  save(conn, findings, source) -> int        写 quality_flags + block 级出池
  repair(conn, findings) -> int              执行 Finding 自带的改写（目前只有 R07 补选项）
  report(conn) -> str                        按 flag 汇总（markdown）
  close_gate(conn, rids=None, apply_=False)  闸门闭环：复算后出池 + 清过期 flag
  check_q(q) -> [(flag, sev, detail)]        单题判据（Q 段 17 条，纯函数）
  seed(conn) -> int                          注册表播种，幂等

Findings 就是 list[dict]，键名直接对齐 quality_flags 的列：
  {'qid','rid','flag','sev','detail','patch'}     patch 只在需要改写时有值

判据住哪：
  · 结构类 Q01–Q13 —— 就在本文件，吃 (q, ctx)
  · 语义类 R01–R16 —— 函数仍在 tools\issue_scan.py（吃 stem/ans/ana）与本文件 r06/r13
  · 表 issue_registry 决定「跑哪些、什么 flag、什么严重度、哪几科才跑、进不进闸」
  · gate=1 才是入库时跑的；R03/R08/R15/R16 只做巡检追踪，不在 gate 里，别偷偷打开
"""
import csv
import hashlib
import json
import os
import re
import sqlite3
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, "data", "app.db")
MEDIA = os.path.join(ROOT, "data", "media")

FFFD = "\ufffd"
IMG_RE = re.compile(r"【IMG:([^】]+)】")
BARE_BRACKET = re.compile(r"^[（(]\s*[）)]?\s*$|^[（(]\s*\d+\s*[）)]\s*$")
_EMPTY_BRACKET = re.compile(r"^[（(]\s*[）)]?\s*$")
_SEQ_BRACKET = re.compile(r"^[（(]\s*[1-9]\s*[）)]\s*$")
_SEQ_HINT = re.compile(u"序号|填序|下列|正确|错误|最大|最小|全等|变形|事件|结论|说法|图案|互为|成立|符合")
# 页脚/水印：只认「独占行」的版式残留，不认正文里出现的词（见 quality_gate 的历史注释）
FOOTER = re.compile(r"【\s*来源\s*】|^\s*第\s*\d+\s*页\s*$|^\s*共\s*\d+\s*页\s*$|"
                    r"^\s*(?:（解析版）|（学生版）|（含答案）)\s*$|"
                    r"学科网|组卷网|菁优网|21世纪教育网|二一教育|"
                    r"(?:关注|扫码)[^\n]{0,12}公众号", re.M)
TAIL_OPEN = re.compile(r"(如下|下列|以下各题|如图|如下图|右图|见图)\s*[：:。，,]?\s*$")
MIX_OPT = re.compile(r"[A-D]\s*[．.]")
NEXT_Q = re.compile(r"\n\s*(\d{1,3})\s*[．.、]\s*(?=[^\d\n])")
BLANK = re.compile(r"（\s*）|\(\s*\)|＿+|____+|___")


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _flat(s):
    return re.sub(r"[\s\u3000]", "", s or "")


# ==================== 结构类判据 Q01–Q13 ====================
# 每个函数吃 (q, ctx)，返回 None（通过）/ detail 字符串 / (detail, sev)
# 这些判据的行为从 quality_gate.py 原样搬来，逐字未动——改判据等于改口径，不是重构。

def c_empty_stem(q, ctx):
    """判断题「今年的二月28天．」、填空「最大的一位数是 。」都是完整题，
    一刀切 <10 字会把整册小学判断填空全打进闸。"""
    s = _flat(q["stem"])
    if not s:
        return "题干为空"
    if q["qtype"] in ("choice", "fill", "judge"):
        if len(s) < 3:
            return "题干仅 %d 字：%s" % (len(s), s[:20])
        return None
    if len(s) < 12 and not BLANK.search(s) and not re.search(r"证|求|计算|化简|解方程|判断|说明|比较", s):
        # 抽取层常把填空下划线抽成空格：原文有空格紧邻标点/「的」、或等号旁空格，就是正常填空题
        raw = q["stem"] or ""
        if len(re.findall(u'[\\u4e00-\\u9fff]', s)) >= 2 and (
                re.search(u'\\u3000|\\s{2,}|\\s[，,。．.；;：:？?]|[，,。．.；;：:？?]\\s|\\s的', raw)
                or re.search(u'＝|=\\s|\\s=', raw)):
            return None
        # 短但有配图的正常小学题（「录音机比书贵多少元？」「把左边的7个圈起来。」）不算空壳；
        # 只有纯字母/数字/符号串（building、30°，30°，30°、（1）-1（2）-34）才是抽取碎片
        if len(re.findall(u'[\\u4e00-\\u9fff]', s)) >= 3 and re.search(
                u'？|\\?|多少|几|什么|怎样|如何|请|把|将|圈|连|画|填|选|判断|改|写|找|数一数|看一看', s):
            return None
        return "题干仅 %d 字且无填空位：%s" % (len(s), s[:20])


# §D521-I 题干纯空壳：剥净填空线/括号/√/运算符/点号后，既无汉字、无英文单词、无数字、无选项字母串，
# 题干正文在矢量层丢失，文本层只剩残片。可能正文在未绑定题图内，sev2 只标不出池（回源看图链路）。
_SHELL_HAN = re.compile(u"[一-龥]")
_SHELL_WORD = re.compile(u"[A-Za-z]{3,}")
_SHELL_OPT = re.compile(u"[A-D][．.、\s]?\d")
_SHELL_DIGIT = re.compile(u"\d")
_SHELL_ALLOW = re.compile(u"[\s_＿．。；;、/：:（）()【】\-—=＋+×÷°%²³√|.]")


def c_stem_pure_shell(q, ctx):
    s = q.get("stem") or ""
    if not s or IMG_RE.search(s):
        return None
    if _SHELL_HAN.search(s) or _SHELL_WORD.search(s) or _SHELL_OPT.search(s) or _SHELL_DIGIT.search(s):
        return None
    rest = _SHELL_ALLOW.sub("", s)
    if rest:
        return None
    return {"detail": u"题干纯空壳：剥净残片后无汉字/词/数字/算式，正文矢量层丢失", "sev": 2}


def c_relic_stem(q, ctx):
    try:
        import qclean
    except Exception:
        return None
    s = (q["stem"] or "").strip()
    # 「证明：XXX．已知：…求证：…」是标准证明题，不是答案残片；
    # 只有带 ∵/∴ 推导符号的才是解析正文
    if re.match(u'^证明\\s*[：:]', s) and not re.search(u'∵|∴', s):
        return None
    if qclean.is_relic(q["stem"]):
        return "题干以解析/答案段头开始"


def c_ans_is_stem(q, ctx):
    a, s = _flat(q["answer"]), _flat(q["stem"])
    if not a or len(a) < 4:
        return None
    if a == s:
        return "答案与题干完全相同"
    if len(a) >= 6 and a in s and len(a) / max(1, len(s)) > 0.3:
        return "答案占题干 %d%%" % int(100 * len(a) / len(s))


def c_fffd(q, ctx):
    if FFFD in (q["stem"] or ""):
        return "题干含替换字符 U+FFFD"


# 上标丢失：源 PDF/docx 里 x² 被抽成平铺的 x2。只标不改，也不置 txt_bad（那是出池闸）。
_MS_LET = u'a-zA-Z𝑥𝑦𝑧𝑎𝑏𝑐𝑑𝑒𝑓𝑔ℎ𝑖𝑗𝑘𝑙𝑚𝑛𝑜𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤' u'αβγδεζηθικλμνξοπρστυφχψω'
_MS_POW = re.compile(u'(?<![A-Za-z0-9])[%s][0-9](?![0-9.])' % _MS_LET)
_MS_SCR = set(u'⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ' u'₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎')
# 指数平铺语义判据（§191 重做）：区分真幂次与物理量/参数编号下标、单位、样本下标
_EXP_UNIT_TOK = {"m2","m3","cm2","cm3","mm2","mm3","dm2","dm3","km2","km3","s2"}
_EXP_UNIT_TAIL = re.compile(u"(平方|立方|米|厘米|毫米|千克|克|吨|秒|小时|分钟|公顷|千米|焦耳|帕|瓦特|升|毫升|辆|件|人|天|元|次|分|℃|°C)")
_EXP_PHY_LET = set(u"vpsFrhηkfdtmgωθμσλδρl")
_EXP_ALG = set(u"(（)）=＝+＋-−×÷·/^")
_EXP_POW_WORD = re.compile(u"(平方|立方|面积|体积|乘方|幂|多项式|二次|完全平方|平方差|展开式|函数|化简|因式|解方程|周长|半径|直径|棱长)")


def _exp_tokens(blob):
    """按前后语境把字母+数字 token 分类，返回真幂次 ALG 列表。"""
    seen = {}
    for m in _MS_POW.finditer(blob):
        t = m.group()
        if t[0].isupper(): continue
        seen.setdefault(t[0], set()).add(t[1])
    paired = {L for L, d in seen.items() if u"1" in d and len(d) >= 2}
    hits = []
    for m in _MS_POW.finditer(blob):
        t = m.group()
        if t[0].isupper(): continue
        prev = blob[m.start()-1] if m.start() > 0 else ""
        nxt = blob[m.end()] if m.end() < len(blob) else ""
        if t[1] in u"01": continue                      # x⁰=1、x¹=x 一般省略，数字 0/1 是下标/系数
        if t[0] in _EXP_PHY_LET: continue              # 物理量/参数/直线编号下标
        if t[0] in paired: continue                    # 同字母 1/2 配对下标（方程根等）
        if nxt in u"、，,；": continue                  # 并列样本下标
        if prev in u"0123456789.%": continue           # 数值后接单位
        if t in _EXP_UNIT_TOK: continue
        if _EXP_UNIT_TAIL.match(nxt) or nxt in u"mgsNPaJLWkV": continue
        alg = (prev in _EXP_ALG or prev.isalpha()) and (nxt in _EXP_ALG or nxt.isalpha())
        if alg:
            hits.append(t)
    return hits


def c_missing_script(q, ctx):
    """题干有「变量紧跟数字」却没有一个上下标字符 —— 高度疑似上标被平铺（x²→x2）。
    只在数理化生效；已有 ^ 或公式图的题不算（那是有意表示或图内公式）。"""
    s = q.get("stem") or ""
    subj = q.get("_subject") or ""
    if not any(k in subj for k in (u'数学', u'物理', u'化学', u'科学')):
        return None
    if len(s) < 12 or u'^' in s or u'^{' in s or u'【IMG' in s or u'【FIG' in s:
        return None
    if any(ch in _MS_SCR for ch in s):
        return None
    hits = [t for t in _MS_POW.findall(s) if not t[0].isupper()]  # 大写为物理元件/标号 L1/S2/A1，合法下标
    if len(hits) >= 2:
        return {"detail": u"变量后数字未标上标（%s 等 %d 处）" % (u''.join(hits[:3]), len(hits)),
                "sev": 2, "patch": {"txt_reason": "missing_script"}}


def c_exp_flat(q, ctx):
    """幂次上标被平铺成「字母+数字」（x²→x2），按前后语义区分真幂次与下标/单位。
    只在数学学科生效；覆盖题干/选项/答案/解析四字段（旧 missing_script 只扫题干，漏选项平铺）。
    只标 sev2 留档，不置 txt_bad、不自动回填——符号层丢失，文本层不可重建幂次（§191）。"""
    subj = q.get("_subject") or ""
    if u"数学" not in subj:
        return None
    fields = [q.get("stem") or "", q.get("options") or "", q.get("answer") or "", q.get("analysis") or ""]
    clean = [IMG_RE.sub("", s) for s in fields]
    blob = " ".join(clean)
    if any(c in _MS_SCR for c in blob) or u"^" in blob:
        return None
    hits = []; opt_hits = []
    for s in clean:
        h = _exp_tokens(s)
        hits += h
    opt_hits = _exp_tokens(clean[1])
    has_word = bool(_EXP_POW_WORD.search(blob))
    ok = (has_word and hits) or (q.get("qtype") == u"choice" and len(opt_hits) >= 2)
    if ok:
        src = hits or opt_hits
        return {"detail": u"幂次上标平铺（%s 等 %d 处，语义识别，待回源）" % (u''.join(src[:3]), len(src)),
                "sev": 2}


# 换行塌陷族（#1885929 型）：函数/解析式里的变量字母被甩成独立短行，夹在被打断的中文句之间。
# 只标 sev2 留档，不置 txt_bad、不自动回填——分行是版式抽取缺陷，文本层拼不回原式（§194）。
_LB_HAN = re.compile(u"[\u4e00-\u9fff]")
_LB_STEP = re.compile(u"^[a-z]\s*[、.．]")          # 步骤标号 a、b、
_LB_FILL = re.compile(u"^[a-z]\s*[=＝]")          # 填空标号 a＝
_LB_OPT = re.compile(u"^[A-D]\s*[、.．:：]")
_LB_ROLE = re.compile(u"^[A-ZＳ]\s*[:：]")
_LB_VAR1 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω]$")
_LB_VAR2 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω][0-9]?$")
_LB_NUM = re.compile(u"^[0-9.]+$")
_LB_COORD = re.compile(u"[（(）),，-]")
_LB_PHY = set(u"vpsFrhρkdtmgωθμσλδ")             # 物理量/元件标注（与 exp_flat 同口径）
_LB_BREAK = re.compile(u"(不论|已知|若|当|则|求|的|与|和|在|轴|值|为|上|中|范围|图象|图像|坐标|定点|公共点|增大|减小|相交|经过|平移|半径|直径|解析式|单调|取值)")
_LB_ALG = re.compile(u"(函数|解析式|反比例|正比例|一次函数|二次函数|方程|代数式|抛物线|双曲线|不等式|待定系数|因式)")
_LB_SEQ = re.compile(u"(数列|等比|等差|\{[a-z])")


def c_line_break(q, ctx):
    """题干变量字母被甩成独立短行（#1885929 型换行塌陷）。
    仅数学/理化且含代数语境；排除选项标签、步骤/填空标号、数列下标、表格数字列、长材料、图注残留。
    sev2 只标不出池，留档待回源复核。"""
    subj = q.get("_subject") or ""
    if not any(k in subj for k in (u"数学", u"物理", u"化学", u"科学")):
        return None
    stem = q.get("stem") or ""
    if len(_LB_HAN.findall(stem)) >= 180 or _LB_SEQ.search(stem):
        return None
    if len(MIX_OPT.findall(stem)) >= 2:
        return None
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 3:
        return None
    # 表格裸数字列（坐标碎片带括号/逗号不计）
    bare = sum(1 for x in lines if _LB_NUM.match(_flat(x)) and not _LB_COORD.search(x))
    if bare >= 3:
        return None
    if not _LB_ALG.search(stem):
        return None
    real = []
    for i, ln in enumerate(lines):
        c = _flat(IMG_RE.sub("", ln))
        if not c:
            continue
        if _LB_OPT.match(ln) or _LB_ROLE.match(ln) or _LB_STEP.match(ln) or _LB_FILL.match(ln):
            continue
        if not (_LB_VAR1.match(c) or (_LB_VAR2.match(c) and len(c) <= 2)):
            continue
        if c in _LB_PHY:
            continue
        near_img = any(IMG_RE.search(x) for x in lines[max(0, i - 1):i] + lines[i + 1:i + 2])
        if near_img:
            continue
        win = " ".join(lines[max(0, i - 2):i] + lines[i + 1:i + 3])
        if len(_LB_HAN.findall(win)) >= 2 and _LB_BREAK.search(win):
            real.append(c)
    if len(real) < 2:
        return None
    return {"detail": u"变量字母换行塌陷（%s 等 %d 处独立行，待回源）" % (u"".join(real[:3]), len(real)),
            "sev": 2}


def c_mix_opt(q, ctx):
    """题干里带 A. B. C. 选项标记。options 齐全只是冗余（warn），丢了才是真坏（block）。"""
    s = q["stem"] or ""
    if q["qtype"] != "choice":
        return None
    marks = {m.group(0)[0] for m in MIX_OPT.finditer(s)}
    if len(marks) < 3:
        return None
    try:
        n_opts = len(json.loads(q["options"] or "[]"))
    except Exception:
        n_opts = 0
    d = "题干里出现 %s 选项标记" % "、".join(sorted(marks)) + \
        ("（options 齐全，题干冗余）" if n_opts >= 2 else "（options 缺失，选项没切出来）")
    return (d, 2) if n_opts >= 2 else (d, 1)


def c_stem_next_q(q, ctx):
    """题干吞进后面几道题。数学直接 block；语文/英语常是「一篇材料 + 几道小题」，只 warn。"""
    s = q["stem"] or ""
    subj = (q.get("_subject") or "")
    for m in NEXT_Q.finditer(s):
        if m.start() < 60:
            continue
        n = m.group(1)
        if str(n) == str(q["seq"]) or not (0 < int(n) <= 200):
            continue
        d = "题干第 %d 字处接第 %s 题（本题 seq=%s）" % (m.start(), n, q["seq"])
        if re.search(r"语文|英语", subj):
            return (d + "（材料合并？）", 2)
        return d


# 表格行：| 单元格 | 单元格 | 单元格 |（>=3 列），用于识别选项内容被平铺成题干表格
_TBL_ROW = re.compile(r'(\|\s*[^|]+\s*){3,}\|')
# 选项标号冒充：去图/竖线/标点后只剩 A–D 单字母
_OPT_LABEL = re.compile(r'[A-D]')


def c_opt_bad(q, ctx):
    try:
        opts = json.loads(q["options"] or "[]")
    except Exception:
        opts = []
    if not isinstance(opts, list):
        return "选项不是数组（%s）" % type(opts).__name__
    # 空项：某一路选项整段没切出来（§103 那批 396 条回填 / 151 条出池就是这个形态）。
    # 学生看到的选项直接缺一项，属于「题面不可用」，必拦。
    # 判据不限 choice：multi（多选）同样有选项，2026-12-14 普查 multi 有 27 条空项在池内。
    empt = [i + 1 for i, o in enumerate(opts)
            if not ("" if o is None else str(o)).strip()]
    if empt:
        return {"detail": "选项含空项（第 %s 项）" % "、".join(str(i) for i in empt[:4]),
                "sev": 1, "patch": {"opts_bad": 1}}
    if q["qtype"] in ("choice", "multi") and len(opts) < 2:
        return "选择题选项只有 %d 项" % len(opts)
    # 选项抽空为标号（§213.2）：每项去图/竖线/标点后只剩 A–D 单字母，选项内容被平铺成
    # 题干竖线表格，或四张装置图堆在题干；学生看到的选项只有字母，题面不可用，sev1 拦。
    if q["qtype"] in ("choice", "multi") and len(opts) >= 2:
        cores = [re.sub(r'[|\s．.、:：]', '', IMG_RE.sub('', str(o))) for o in opts]
        if (any(c in ('A', 'B', 'C', 'D') for c in cores)
                and all(not c or _OPT_LABEL.fullmatch(c) for c in cores)):
            stem = q.get("stem") or ""
            if _TBL_ROW.search(stem) or len(IMG_RE.findall(stem)) >= len(opts):
                return {"detail": "选项抽空为标号：表格/装置图平铺堆题干，选项内容缺失",
                        "sev": 1, "patch": {"opts_bad": 1}}


def c_img_missing(q, ctx):
    s = q["stem"] or ""
    miss = [fn for fn in IMG_RE.findall(s)
            if not os.path.exists(os.path.join(MEDIA, str(q["resource_id"]), fn))]
    if miss:
        return "图文件缺失 %d 张：%s" % (len(miss), miss[0])


def c_stem_tail_open(q, ctx):
    s = (q["stem"] or "").rstrip()
    # 作答引导型：「证明/解答过程如下：」后接学生填空线，属题干正常结尾，豁免
    if re.search(u"(证明|解答)过程如下：?$", s) and u"____" in s:
        return None
    m = TAIL_OPEN.search(s)
    if m and len(s) < 400:
        return "题干停在「%s」后面无内容" % m.group(1)


def c_footer(q, ctx):
    s = q["stem"] or ""
    m = FOOTER.search(s)
    if m:
        return "题干含页脚/水印：「%s」" % m.group(0).strip()[:20]


def c_stem_long(q, ctx):
    """只作 warn：1,300–1,600 字题干多数是语文/英语阅读材料，真坏题交给 c_stem_next_q。"""
    n = len(_flat(q["stem"]))
    if n > 1200:
        return "题干 %d 字（含阅读材料或下一题，需人工核）" % n


def c_ans_empty_bracket(q, ctx):
    a = (q["answer"] or "").strip()
    if not a:
        return None
    if _EMPTY_BRACKET.match(a):
        return "答案只有空括号：%s" % a[:10]
    # 括号包单个序号（1）-（9）：题干为填序号/选择题时答案合法，豁免；
    # 多位数括号（如进制答案 (1011011)）或无序号提示仍判异常。
    if _SEQ_BRACKET.match(a):
        text = (q.get("stem") or "") + (q.get("options") or "")
        if _SEQ_HINT.search(text):
            return None
    if BARE_BRACKET.match(a):
        return "答案只有空括号：%s" % a[:10]


def c_analysis_mixed(q, ctx):
    a = q["analysis"] or ""
    m = re.search(r"题型\s*[一二三四五六七八九十]+", a)
    if not m:
        return None
    tail = a[m.start():m.start() + 120]
    n = re.search(r"\n\s*(\d{1,3})\s*[．.、]", tail)
    if n and str(n.group(1)) != str(q["seq"]):
        return "解析中段出现「题型X」+第 %s 题（本题 %s）" % (n.group(1), q["seq"])


# code, flag, 中文名, 函数, sev
BARE_LED = re.compile(
    u"[（(]?(?:计算|解方程|解不等式组|解不等式|化简|求值|求下列各|直接写出得数|口算|"
    u"列式计算|脱式计算|竖式计算|简便计算|填空|看图填空|看图列式|看图写数|判断|选择)[）)]?[:：]?")
BARE_JUNK = re.compile(u"[（）()、，,．.：:；;＿_\\-—＝=]")
BARE_SCORE = re.compile(u"[（(]?本题满分[0-9]+分[）)]?。?$")


def c_bare_stem(q, ctx):
    """题干只剩「计算：」「（本题满分X分）」这类纯指令/分值行，没有任何题目内容。

    注意：不碰短算式（「计算：15+16＝」去指令后仍有 1516，正常入库）。
    """
    raw = q["stem"] or ""
    if "【FIG" in raw or len(_flat(raw)) >= 12:
        return None
    try:
        o = json.loads(q["options"] or "[]")
        if isinstance(o, list) and len(o) >= 2:
            return None
    except (ValueError, TypeError):
        pass
    s = re.sub(r"\s", "", raw)
    if BARE_SCORE.match(s):
        return "题干只剩分值行：%s" % s[:20]
    t = BARE_JUNK.sub("", BARE_LED.sub("", s))
    if len(t) <= 1:
        return "题干只剩指令词：%s" % s[:20]


# 题干混入答案区：答案区标题行（"XX试卷参考答案"/"答案及评分标准"）被抽进题干尾部，
# 或题干中段出现【答案】/【答案解析】标记。这是答案泄漏，学生能直接看到答案。
_ANS_HEAD = re.compile(u'(参考答案|答案及评分标准|答案及评分细则|答案解析|答案及详解|答案与解析|答案及解析|答案|解析)'
                       u'\\s*[：:]?\\s*$')
_ANS_HEAD_BAD = re.compile(u'？|\\?|的|多少|求|填|问题|同学|写')
_ANS_BLOCK = re.compile(u'(?:^|\\n)\\s*[^\\n]{0,45}?(?:参考答案|答案及评分标准|答案及评分细则|答案及解析|答案与解析|答案解析|答案及详解)'
                        u'\\s*(?:[：:]|[及与])?[^\\n]{0,20}\\s*$', re.M)
_ANS_MARK = re.compile(u'【\\s*(?:参考)?答案(?:及解析|与解析|解析)?\\s*】')


def c_stem_ans_block(q, ctx):
    s = (q["stem"] or "").rstrip()
    if not s:
        return None
    if _ANS_MARK.search(s):
        return "题干含【答案】标记"
    ls = [x.strip() for x in s.split("\n") if x.strip()]
    if ls:
        last = ls[-1]
        if len(last) <= 60 and _ANS_HEAD.search(last) and not _ANS_HEAD_BAD.search(last):
            return "题干尾部是答案区标题：%s" % last[:26]
    m = _ANS_BLOCK.search(s)
    if m and m.start() >= 6 and len(re.sub(r"\s", "", s[:m.start()])) >= 6:
        return "题干中段出现答案区卷头：%s" % m.group(0).strip()[:26]


_TAIL_TITLE_WORDS = set(u'''能力提升练 体验中招 拓展培优练 巩固练习 基础巩固 课时作业 课后作业 同步练习
能力提升 拓展提升 培优练习 中考链接 素养提升 核心素养 参考答案 解析 答案 页 复习巩固
综合提升 拓展延伸 直击中考 链接中考 真题演练 随堂练习 课后练习 当堂检测'''.split())


def c_stem_tail_title(q, ctx):
    """题干尾行只剩栏目名/页码/答案标题（「能力提升练」「拓展培优练」「页」「XX答案」）。"""
    s = (q["stem"] or "").rstrip()
    if len(_flat(s)) < 40:
        return None
    last = s.split("\n")[-1].strip()
    fl = _flat(last)
    if not fl or len(fl) > 16:
        return None
    if fl in _TAIL_TITLE_WORDS or fl.endswith(u'答案'):
        return "题干尾行是栏目名/答案标题：%s" % last[:16]


# 题干里直接写着答案：解析的收尾语「故选：B．」「故答案为…」被抽进了题干。
# 这类是解法内容混入题面，学生一眼看到答案，必须拦住。
# 注意：不抓「答：____」这种答题空位（那是原卷给学生的书写位，正常形态）。
_LEAK_TAIL = re.compile(u'(故选\\s*[：:]\\s*[A-DＡ-Ｄ]|故答案为)')


def c_ans_leak(q, ctx):
    s = q["stem"] or ""
    m = _LEAK_TAIL.search(s)
    if not m:
        return None
    if len(_flat(s)) < 6:        # 只剩标记本身也算坏题，一并拦
        return "题干只剩解法收尾语「%s」" % m.group(1).strip()[:8]
    ctxs = s[max(0, m.start() - 24):min(len(s), m.end() + 10)].replace("\n", " ")
    return "题干含解法收尾语「%s」：…%s…" % (m.group(1).strip()[:8], ctxs)


# 题干尾部直接就是答案值（§D435）：原卷把填空答案跟题干写在同一行，解析时答案被当题干文本抽进来。
# 和 Q20 的区别：Q20 抓的是「故选：B」「故答案为」这类解法收尾语；这里没有标记，纯粹是答案值粘在题干尾巴上。
_ANS_GENERIC = {u'正确', u'错误', u'对', u'错', u'是', u'否', u'真', u'假', u'√', u'×', u'×',
                u'以上都对', u'以上都不对', u'均为正确'}
_ANSWER_STRUCT = re.compile(u'^[一二三四五六七八九十]+[、．.]|选一选|填一填|判断题|选择题|填空题|'
                            u'计算题|解答题|应用题|口算题|操作题|综合题|解决问题|复习巩固|能力提升')
_ANSWER_INSTR = re.compile(u'抄写|照样子|读一读|写一写|默写|描一描|连一连|涂一涂|圈一圈|仿写|'
                           u'看图写话|请将下面|用楷书')
_ANSWER_TITLE = set(_TAIL_TITLE_WORDS) | {u'素养提升我最强', u'素养提升', u'实践与应用', u'实践操作',
                                          u'操作与计算', u'计算与操作', u'综合运用'}
_WORDY = re.compile(u'[0-9A-Za-z]')
_NZ_TRANS = {ord(u'（'): u'(', ord(u'）'): u')', ord(u'，'): u',', ord(u'。'): u'.',
             ord(u'：'): u':', ord(u'−'): u'-', ord(u'－'): u'-', ord(u'＝'): u'=', ord(u'．'): u'.'}
_NZ_TAIL = re.compile(u'[\\s\\.。，,；;：:　]+$')
# §D513 题干尾部嵌答案值：引导词(为/是) + 答案值 + 常见单位 + 句末（#1738869 型）
_TAIL_UNIT = u'(?:cm²|m²|cm|m|s|km|°|元|分|kg|g|%)?'
_ANSWER_NUM = re.compile(u'^\\d+(?:\\.\\d+)?$')
_STEM_TAIL_NUM = re.compile(u'([为是]\\s*)\\d+(?:\\.\\d+)?\\s*' + _TAIL_UNIT + u'[．。\\s]*$')
# §D516 答案本身是空壳占位（(1)(2) 无实际值）或符号塌陷残片（结尾运算符/左括号/逗号）：题干公式层丢失，文本层修不回，留档
_ANSWER_SHELL_LBL = re.compile(u'[(（]\\s*[1-9]\\s*[)）]')
_ANSWER_TAIL_FRAG = re.compile(u'[+\\-－−﹣×÷=≤≥＜＞(（,，/或]$')
_ANSWER_CMP_ONLY = re.compile(u'^[＞＜=≥≤<>]$')
# §D520-Q 纯比较/判断符号序列（＞ ＞ ＝ ＜ …）是合法填空答案，不判塌陷残片
_ANSWER_CMP_SEQ = re.compile(u'^[＞＜=≥≤<>√×、,，;；。\\s]+$')
_ANSWER_PAREN = re.compile(u'[（(]')
# §D517 坐标残片：(0,)、(﹣,0)、(0，)——括号内至少一个分量为空（纵坐标/横坐标丢失，公式层塌陷）
_ANS_COORD_FRAG = re.compile(u'^[（(]\\s*[−-﹣]?([\\d.]*)\\s*[,，]\\s*[−-﹣]?([\\d.]*)\\s*[)）]$')
# §D517 比例/分式碎片：BD CE、AB CD 这种两个字母对空格分隔，无数字/运算符/中文（比例式分子分母塌陷）
# 在原始答案（留内部空格）上判，_nz 会删掉空格把两段连成 BDCE
_ANS_RATIO_FRAG = re.compile(u'^[A-Za-z]{1,3}\\s+[A-Za-z]{1,3}$')


def _nz(s):
    """题干/答案归一：去空白、全角括号与常见标点转半角、去尾标点。"""
    s = _flat(s).translate(_NZ_TRANS)
    return _NZ_TAIL.sub('', s)


def _tail_cut(stem, ans):
    """题干尾部正好是 answer → 返回截断后的题干；否则 None。按字符从尾部对齐，答案内部的空白忽略。"""
    na = _nz(ans)
    if len(na) < 2:
        return None
    i, cnt = len(stem), 0
    while i > 0 and cnt < len(na):
        i -= 1
        if stem[i] not in u' \t\r\n\u3000':
            cnt += 1
    if _nz(stem[i:]) != na:
        return None
    return stem[:i]


def c_stem_has_ans(q, ctx):
    """题干尾部=答案值：能安全截断的当场截（sev=0 带 patch），截完太短的整题拦（sev=1）。"""
    st = q["stem"] or u''
    an = q["answer"] or u''
    if not st.strip() or not an.strip():
        return None
    if (q["qtype"] or u'') not in (u'fill', u'solve', u'choice', u'judge'):
        return None
    # §D513：剥离尾部连续 IMG 标记，匹配在正文，patch 拼回，避免图标记挡掉句末锚定
    tail_m = re.search(u'(?:\\s*【IMG:[^】]*】)+$', st)
    tail_img = tail_m.group(0) if tail_m else u''
    st_body = st[:tail_m.start()] if tail_m else st
    na = _nz(an)
    if na in _ANS_GENERIC:
        return None
    # §D516 答案空壳占位 (1)(2) / 符号塌陷残片尾：题干公式层丢失，修不回，留档
    if not _ANSWER_SHELL_LBL.sub(u'', na).strip():
        return {"detail": u'答案是空壳占位「%s」（剥掉小问标号后无实际值，公式层丢失）' % na[:16], "sev": 2}
    if _ANSWER_TAIL_FRAG.search(na) and not re.search(u'[0-9)）。°%]$', na) and not _ANSWER_CMP_ONLY.match(na) and not _ANSWER_CMP_SEQ.match(na):
        return {"detail": u'答案是符号塌陷残片「%s」（结尾运算符/括号，公式层丢失）' % na[:16], "sev": 2}
    if na.count(u'(') + na.count(u'（') != na.count(u')') + na.count(u'）'):
        return {"detail": u'答案括号未闭「%s」（公式层塌陷残片）' % na[:16], "sev": 2}
    # §D517 坐标残片：括号内至少一个分量为空（横/纵坐标丢失）
    _cm = _ANS_COORD_FRAG.match(na)
    if _cm and (not _cm.group(1) or not _cm.group(2)):
        return {"detail": u'答案是坐标残片「%s」（缺一个分量，公式层塌陷）' % na[:16], "sev": 2}
    # §D517 比例/分式碎片：两个字母对（BD CE），无数字运算符；在留空格的原始答案上判
    _an_raw = _NZ_TAIL.sub(u'', (an or u'').strip())
    _rp = _an_raw.split()
    # §D520-Q 纯大写字母对（多选选项 BD/AB、线段标号）不是比例碎片，豁免
    _upper_pair = len(_rp) == 2 and all(p.isalpha() and p.isupper() for p in _rp)
    if _ANS_RATIO_FRAG.match(_an_raw) and not _upper_pair:
        return {"detail": u'答案是比例式碎片「%s」（分子分母塌陷为字母对）' % na[:16], "sev": 2}
    is_num = bool(_ANSWER_NUM.match(na))
    if len(na) < 2 and not is_num:
        return None
    cut = _tail_cut(st_body, an)
    if cut is None:
        # §D513：尾部答案值后挂单位（cm²/s/…），既有纯对齐截不中；先剥单位再对齐
        m = _STEM_TAIL_NUM.search(st_body)
        if m and is_num:
            tn = re.search(u'(\\d+(?:\\.\\d+)?)', st_body[m.start():])
            if tn and tn.group(1) == na:
                cut = st_body[:m.start()] + m.group(1) + u'____'
    if cut is None:
        return None
    keep = _flat(cut)
    detail = u'题干尾部就是答案「%s」' % na[:24]
    # 边界闸：切点前最后一个实字符与答案首字符都是数字/字母 → 是从更长数字串里切出来的（「=1.25」被答案「25」命中）
    tailp = _NZ_TAIL.sub(u'', cut.rstrip())
    if tailp and _WORDY.match(tailp[-1]) and _WORDY.match(na[0]):
        return {"detail": detail + u'（与前面的数字/字母连成一体，不是独立答案）', "sev": 2}
    # §D520-Q 纯大写字母对（选项 BD/AB、比例式线段行）是题干求证式/选项答案，不是嵌尾答案，不截
    _rp = (an or u'').split()
    if len(_rp) == 2 and all(p.isalpha() and p.isupper() for p in _rp):
        return {"detail": detail + u'（答案为大写字母选项/线段对，属题干求证式或选项答案，不截）', "sev": 2}
    # 同一答案在题干里出现两次以上 → 是「填空已填答案」形态（空格里被填进了答案），不是尾部粘连，不截
    if len(na) >= 2 and _nz(st).count(na) >= 2:
        return {"detail": detail + u'（题干多处已填同一答案，属填空已填形态，需另案处理）', "sev": 2}
    # 答案字段其实是板块标题/栏目名：删题干尾部这段，同时把答案字段清空、改回待补
    if _ANSWER_STRUCT.search(na) or na in _ANSWER_TITLE:
        new = _NZ_TAIL.sub(u'', cut.rstrip()) + tail_img
        if len(_flat(new)) < 8:
            return {"detail": detail + u'（是板块标题，非答案）', "sev": 1}
        return {"detail": u'题干尾部是栏目名「%s」（不是答案），已删并清空答案字段' % na[:16], "sev": 0,
                "patch": {"stem": new, "answer": u'', "has_answer": 0}}
    if _ANSWER_INSTR.search(_flat(cut)[-40:]):
        return {"detail": detail + u'（抄写/示范类题，需人工判）', "sev": 2}
    if len(keep) < 8:
        return {"detail": detail + u'，截断后题干只剩 %d 字' % len(keep), "sev": 1}
    new = _NZ_TAIL.sub(u'', cut.rstrip()) + tail_img
    return {"detail": detail + u'，已从题干截掉', "sev": 0, "patch": {"stem": new}}


# ============ 2026-12-29 解析入库防同类缺陷（P1）============
# 这七条都进 gate（sev=1）：active flag 落库 + qa.save 当场把 pickable 置 0。
# 判据实现在本文件里，不依赖 pool_gate / pick_rules 的并发改动；口径与它们保持一致。
_P1_IMG_ANY = re.compile(r"【(?:IMG|FIG):[^】]+】")
_P1_MEANING = re.compile(r"[A-Za-z0-9\u4e00-\u9fff]")

# 占位答案：见解析/见详解/略/详见解析 等（与 pick_rules 答案闸同口径，并补齐历史漏项）
_P1_ANS_PLACEHOLDER = {
    u"略", u"答案略", u"见解析", u"见详解", u"详见解析", u"详见详解", u"答案见解析",
    u"解析见答案", u"见答案", u"见解答", u"无", u"无答案", u"/", u"\\", u"-", u"—", u"--",
}
_P1_ANS_PLACEHOLDER_RE = re.compile(
    u"(?:详见|见)\\s*(?:解析|详解|解答)|详见答案|答案见解析|解析见答案")

_P1_FILL_SUB1 = re.compile(u"[（(]\\s*[1１]\\s*[)）]")
_P1_FILL_SUB2 = re.compile(u"[（(]\\s*[2２]\\s*[)）]")
# 解答题里的填空线：下划线（____ / ＿＿）或空的括号填空（　）/ ( )
_P1_SOLVE_BLANK = re.compile(u"_{3,}|＿{2,}|[（(]\\s*[）)]")

# 页码/页脚/试卷头（不从 pool_gate 借，避免并发改动导致入库闸静默失效）
_P1_PAGE_FULL = re.compile(u"第\\s*[0-9一二三四五六七八九十]+\\s*页\\s*[，,]?\\s*共\\s*[0-9]+\\s*页")
_P1_PAGE_SEP = re.compile(u"第\\s*[^\\u4e00-\\u9fa5\\d]{1,4}\\s*\\d+\\s*页")
_P1_PAGE_BARE = re.compile(u"第\\s*\\d{1,4}\\s*页")
_P1_PAGE_TOTAL = re.compile(u"共\\s*\\d+\\s*页")
_P1_OPTION_PAGE = re.compile(u"^\\s*\\d{1,3}\\s*页\\s*$|\\s+\\d{1,3}\\s*页\\s*$")
_P1_HEADER_PATS = (
    re.compile(u"(?:^|\\n)\\s*(?:绝密|机密|秘密)\\s*[★☆*]?\\s*(?:启用前|试卷)?", re.M),
    re.compile(u"(?:^|\\n)\\s*(?:注意事项|考生注意|考生须知)\\s*[:：]?", re.M),
    re.compile(u"(?:^|\\n)\\s*(?:姓名|班级|考号|学号|座位号|准考证号)\\s*[:：]", re.M),
    re.compile(u"(?:^|\\n)\\s*(?:考试时间|测试范围|考试范围|满分|命题人|审核人|试卷说明|答题时间)\\s*[:：]", re.M),
    re.compile(u"(?:^|\\n)\\s*本(?:试)?卷共\\s*\\d+\\s*(?:小?题|页|分)", re.M),
    re.compile(u"(?:^|\\n)\\s*20\\d{2}\\s*[-—~至]\\s*20\\d{2}\\s*学年", re.M),
)

# 下一题 / 分卷 / 答案区段头
_P1_SPLIT_MARK = re.compile(
    r"第\s*[ⅠⅡⅢⅣIV一二三四五六七八九十\d]+\s*卷"
    r"|(?:^|\n)\s*[一二三四五六七八九十]+\s*[、．.]\s*"
    r"(?:选择题|单选题|多选题|填空题|判断题|计算题|解答题|应用题|综合题)"
    r"|分卷\s*[一二三四五六七八九十\d]*")
_P1_NEXT_Q = re.compile(
    r"\n\s*(\d{1,3})\s*[．.、]\s*(?="
    r"计算|求|已知|如图|下列|解|化简|若|一个|某|小|阅读|请|在|关于|"
    r"下列说法|下列各|选择题|填空题|解答题|判断|选择|填空)")
_P1_SECTION_MARK = re.compile(
    u"【\\s*(?:详解|解析|分析|解答|点睛|考点|点评|小题详解|答案)\\s*】"
    u"|(?:^|\\n)\\s*(?:答案|解析|详解)\\s*[:：]", re.M)

_P1_FW_LETTERS = str.maketrans("ＡＢＣＤＥ", "ABCDE")
_P1_JUDGE_OK = {"对", "错", "正确", "错误", "√", "×", "T", "F", "TRUE", "FALSE", "是", "否"}


def _answer_is_image_only(answer):
    """答案只有 IMG/FIG 图片标签（剥掉图片与标点后无文字/数字）。"""
    s = answer or ""
    if "【IMG:" not in s and "【FIG:" not in s:
        return False
    rest = _P1_IMG_ANY.sub("", s)
    rest = re.sub(u"[\\s\\u3000，,。.、；;：:！!？?（）()\\[\\]【】\\-—…/]+", "", rest)
    return not rest or not _P1_MEANING.search(rest)


def _answer_is_placeholder(answer):
    """占位答案：见解析/见详解/略/详见解析 等。"""
    s = (answer or "").strip()
    if not s:
        return False
    key = re.sub(r"\s+", "", s).strip(u"。.；;，,")
    if key in _P1_ANS_PLACEHOLDER:
        return True
    return bool(_P1_ANS_PLACEHOLDER_RE.search(key))


def _choice_answer_problem(qtype, answer, has_answer=None):
    """choice/multi/judge 答案形态校验，返回问题说明或 None（与 pick_rules 同口径）。"""
    t = (qtype or "").strip()
    ans = "" if answer is None else str(answer).strip()
    if t not in ("choice", "multi", "judge"):
        return None
    if not ans:
        if has_answer in (0, "0", False):
            return None
        return "答案为空"
    if t == "judge":
        if ans.upper() not in _P1_JUDGE_OK:
            return "判断题答案异常：%s" % ans[:20]
        return None
    compact = re.sub(u"[\\s\\u3000,，、;；]+", "", ans.upper().translate(_P1_FW_LETTERS))
    letters = re.findall(r"[A-E]", compact)
    residual = re.sub(r"[A-E]", "", compact)
    if residual:
        return "%s答案含非选项字符：%s" % ("选择" if t == "choice" else "多选", ans[:20])
    if t == "choice":
        if len(letters) != 1:
            return "单选题答案不是单个字母：%s" % ans[:20]
        return None
    if not (1 <= len(letters) <= 5):
        return "多选题答案字母数量异常：%s" % ans[:20]
    if len(set(letters)) != len(letters):
        return "多选题答案有重复字母：%s" % ans[:20]
    return None


def _fill_subparts_problem(stem, answer):
    for field, s in ((u"题干", stem or ""), (u"答案", answer or "")):
        if _P1_FILL_SUB1.search(s) and _P1_FILL_SUB2.search(s):
            return u"填空题%s含 (1)(2) 多小问（答题框只有一个，需拆题/改解答题）" % field
    return None


def _page_or_header_problem(stem, options):
    s = stem or ""
    if s:
        m = _P1_PAGE_FULL.search(s)
        if m:
            return u"题干混入页脚：%s" % m.group(0)[:24]
        m = _P1_PAGE_SEP.search(s)
        if not m:
            # 裸「第2页」：只在行首/空白/标点后拦，避开正文里的「课本第39页」
            for cand in _P1_PAGE_BARE.finditer(s):
                i = cand.start()
                if i == 0 or s[i - 1] in " \t\r\n\u3000，,。；;：:（(【[、!?！？":
                    m = cand
                    break
        if m:
            return u"题干混入页码：%s" % m.group(0)[:24]
        m = _P1_PAGE_TOTAL.search(s)
        if m:
            return u"题干混入总页数：%s" % m.group(0)[:24]
        for pat in _P1_HEADER_PATS:
            m = pat.search(s)
            if m:
                return u"题干混入试卷头：%s" % m.group(0).strip()[:24]
    opts = (options or "").strip()
    if opts and opts not in ("[]", "null"):
        try:
            arr = json.loads(opts)
        except Exception:
            arr = [opts] if u"页" in opts else []
        if isinstance(arr, list):
            for i, o in enumerate(arr):
                os_ = "" if o is None else str(o)
                if _P1_OPTION_PAGE.search(os_):
                    return u"第 %s 个选项尾部混入页码：%s" % (chr(65 + i), os_[:24])
    return None


def _split_or_next_problem(stem, seq=None, subject=""):
    s = stem or ""
    if not s:
        return None
    m = _P1_SPLIT_MARK.search(s)
    if m:
        return u"题干混入分卷/大题标题：%s" % m.group(0).strip()[:24]
    m = _P1_SECTION_MARK.search(s)
    if m:
        return u"题干混入答案/解析段头：%s" % m.group(0).strip()[:24]
    m = _P1_NEXT_Q.search(s)
    if m:
        if re.search(u"语文|英语", subject or ""):
            return None          # 语英材料合并交给 Q11 warn，不在本判据重复 block
        if str(m.group(1)) != str(seq):
            return u"题干混入下一题标记：%s" % m.group(0).strip()[:24]
    return None


# 对外可复用的纯函数（answer_fill / 回归测试 / 其他入库入口）
answer_is_image_only = _answer_is_image_only
answer_is_placeholder = _answer_is_placeholder
choice_answer_problem = _choice_answer_problem


def c_ans_img_only(q, ctx):
    """答案纯图片（fill/choice 等自动判分题无法比对；解答题答案图也无法判分）。"""
    a = q.get("answer") or ""
    if not a.strip():
        return None
    if _answer_is_image_only(a):
        return "答案纯图片（无文本可判分）：%s" % a.strip()[:24]


def c_ans_placeholder(q, ctx):
    a = q.get("answer") or ""
    if not a.strip():
        return None
    if _answer_is_placeholder(a):
        return "占位答案：%s" % a.strip()[:24]


def c_choice_ans_bad(q, ctx):
    d = _choice_answer_problem(q.get("qtype"), q.get("answer"), q.get("has_answer"))
    return d or None


def c_fill_subparts(q, ctx):
    if (q.get("qtype") or "") != "fill":
        return None
    return _fill_subparts_problem(q.get("stem") or "", q.get("answer") or "")


def c_solve_blank(q, ctx):
    if (q.get("qtype") or "") != "solve":
        return None
    s = q.get("stem") or ""
    if _P1_SOLVE_BLANK.search(s):
        return "解答题题干含填空线（应改判为填空题）"


def c_page_leak(q, ctx):
    # 整道题就是页脚交给 R13（保持原口径/原测试），这里只拦题干/选项里混入的页码页脚/试卷头。
    if r13_footer(q, ctx):
        return None
    return _page_or_header_problem(q.get("stem") or "", q.get("options") or "")


def c_next_split(q, ctx):
    s = q.get("stem") or ""
    if not s:
        return None
    return _split_or_next_problem(s, q.get("seq"), q.get("_subject") or "")


_GARB_HOLE = re.compile(u'(设|已知|若|对于|方程|函数|式|表达式|代数式)\\s{1,3}(是|的|为|有|与)')
_GARB_SUB = re.compile(u'[a-zA-Z]\\s{1,3}1\\s{1,3}2(?![0-9０-９])')
_GARB_TAB = re.compile(u'[0-9]\\s{1,3}[0-9]\\s{1,3}[0-9]\\s{1,3}[0-9]')
_GARB_ERR = re.compile(u'直接保留错解|直接漏解|方程列错|全部无效|不取舍|漏掉限制')
# 下标 2/3 被抽成上标 2/3（D436）：只认数学卷常见的 x y a b m n p q k
_GSUB_L = u'[xXyYaAbBmMnNpPqQkK]'
_GSUB_SEP = u'[\\s、,，]{0,3}'
_GSUB_PAT = [
    (re.compile(u'(%s)1%s\\1\xb2' % (_GSUB_L, _GSUB_SEP)), u'\xb2', u'2'),
    (re.compile(u'(%s)\xb2%s\\1[123]' % (_GSUB_L, _GSUB_SEP)), u'\xb2', u'2'),
    (re.compile(u'(%s)2%s\\1\xb3' % (_GSUB_L, _GSUB_SEP)), u'\xb3', u'3'),
    (re.compile(u'(%s)\xb3%s\\1[4]' % (_GSUB_L, _GSUB_SEP)), u'\xb3', u'3'),
]


def _gsub_fix(stem):
    """把相邻序号对里的上标改回数字，返回 (新题干, 改了几处)"""
    s, n = stem, 0
    for rx, old, new in _GSUB_PAT:
        while True:
            m = rx.search(s)
            if not m:
                break
            cut = m.start() + m.group(0).index(old, len(m.group(1)))
            s = s[:cut] + new + s[cut + len(old):]
            n += 1
    return s, n


def c_stem_garbled(q, ctx):
    """Q23（D436）：PDF 公式层/上下标抽取残缺，题干已读不成题。

    四种形态（老师报 #1912283/#1931523/#1912894/#1913027/#1918715 起）：
      ⓪ 下标 2/3 被抽成上标（`x1，x²`、`y1，y²，y³`）—— 原卷是下标，能当场改回数字（sev=0 带 patch）；
      ① 虚词洞：题干里「设 是」「方程 的」「则 的」这种数学虚词后接空格的断口 ≥2 处
         —— 公式在源 PDF 里是矢量图层，抽文本整段丢掉，只剩文字骨架；
      ② 上下标炸行：单个字母后跟空格 1 空格 2（`y 1 2`、`x 1 2`）—— 上下标被拆成独立行；
      ③ 易错点点评句：短句、无填空线、无问号，讲的是「直接保留错解」「方程列错」这类错因
         —— 「（易错题）」系列 PDF 的易错点条目被当成题目入库。
    ①②都排除表格题（表格里「0 1 2 3」是数据，不是断行）。
    """
    st = q['stem'] or u''
    flat = _flat(st)
    if not flat:
        return None
    new, n = _gsub_fix(st)
    if n and new != st:
        if not any(rx.search(new) for rx, _, _ in _GSUB_PAT):
            return {u"detail": u'下标序号被抽成上标（%d 处），已改回数字' % n, u"sev": 0,
                    u"patch": {u"stem": new}}
        return {u"detail": u'下标序号被抽成上标（%d 处），改后仍有残留' % n, u"sev": 1}
    tab = (u'表' in flat) or bool(_GARB_TAB.search(st))
    n2 = len(_GARB_HOLE.findall(st))
    if n2 >= 2 and not tab:
        return u'题干公式层缺失：%d 处「虚词+空格」断口（公式矢量层未抽取）' % n2
    if _GARB_SUB.search(st) and not tab:
        return u'上下标炸行：字母与「1 2」被空格拆开'
    if (len(flat) <= 130 and u'_' not in st and u'＿' not in st and u'？' not in flat
            and u'?' not in flat and _GARB_ERR.search(flat)):
        return u'易错点点评句冒充题干'
    return None


_IMG_OK = re.compile(u'【IMG:[^】\\n]{1,160}】')
_IMG_ANY = u'【IMG:'


def c_img_head(q, ctx):
    """IMG 标记断头（§143）：tail 被吞成「【IMG:p59520_344.」，网页上会漏图。

    入库时 img_guard.close_heads 已经尽力补（扩展名还在的直接补、名字被切的到 media 目录找回）；
    补不掉的是图根本没落地，到这儿只标不删（sev=0，进 GATE_KEEP）。
    """
    bad = []
    for f in ('stem', 'options', 'answer', 'analysis'):
        v = q.get(f) or ''
        if not isinstance(v, str) or _IMG_ANY not in v:
            continue
        n = v.count(_IMG_ANY) - len(_IMG_OK.findall(v))
        if n > 0:
            bad.append('%s×%d' % (f, n))
    if not bad:
        return None
    return "IMG 标记断头未闭合：%s" % '、'.join(bad)


_EMPTY_LABEL = re.compile(u'A．\\s*B．\\s*C．\\s*D．')


def c_opt_stack(q, ctx):
    """选项图堆题干（§166）：options 空 + 4 个 IMG 堆在 stem 尾 + 尾部空标签行 A．B．C．D．

    这形态解析时选项没切出来，图全塞进题干，卷面 A/B/C/D 成了空壳。
    修不回来（要回原卷按 x 坐标重排），入库直接拦。
    """
    opts = (q.get('options') or '').strip()
    if opts not in ('', '[]'):
        return None
    stem = q.get('stem') or ''
    imgs = IMG_RE.findall(stem)
    if len(imgs) != 4:
        return None
    if not _EMPTY_LABEL.search(stem):
        return None
    return "选项图堆题干：options 空，stem 尾堆 4 张图 + 空标签行"


# 选项尾部串入解析/答案块（B）：成对推导，或解析/答案/思路前缀
_OPT_RESID_B = re.compile(
    r'∵.*∴|∴.*∵|思路分析|思路解析|解析[:：]|答案[:：]|故答案为|故选|'
    r'【答案】|【思路引导】|【规范解答】|解[:：]\s*[A-D]')
# 选项尾部串入卷头/页眉/来源/大题说明（D）
_OPT_RESID_D = re.compile(
    r'【来源|来源[:：]|Zxxk|学,科,网|21cnj|学年|期中|期末|单元测试|'
    r'第[一二三四五六七八九十\d]+章|本大题|每小题|答题卡|评卷人|更多资料|'
    r'第二节|第[一二三四五六七八九十\d]+节|（学生版）|（解析版）|考点卷|专项卷|'
    r'测试卷|易错题|专题|清单|分层练习|提升卷|综合测试|通关|考点训练|'
    r'巩固训练|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|'
    r'题组[一二三四五六七八九十\d]|题型[一二三四五六七八九十\d]|能力提升练?|例题')


def c_opt_resid(q, ctx):
    """选项尾部混入解析/答案块或卷头页眉残文（切题边界错，挂到末选项尾）。

    sev=2 复核池：选项主体正常、尾部残文可截断摘除；不自动 block 出池。
    排除全 IMG/空选项与内嵌表格；字母并列（A、B 两点）不在此判据内。
    """
    if q.get("qtype") not in ("choice", "multi"):
        return None
    try:
        opts = json.loads(q["options"] or "[]")
    except Exception:
        return None
    if not isinstance(opts, list):
        return None
    hits = []
    for i, o in enumerate(opts):
        t = str(o or "")
        f = _flat(IMG_RE.sub("", t))
        if not f or t.count("|") >= 2:
            continue
        if _OPT_RESID_B.search(t) or _OPT_RESID_D.search(t):
            hits.append(i)
    if not hits:
        return None
    return "选项尾部混入解析/卷头残文：第 %s 项" % "、".join(chr(65 + i) for i in hits)


_SCI_CP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
_SCI_A = re.compile(r'×\s*10(\d{1,2})(?![\d.])')
_SCI_UNIT = re.compile(r'×10\d+\s*(米|人|元|克|千米|吨|秒|分|小时|个|件|本|度)')
_SCI_CALC = re.compile(r'直接写出得数|口算|用简便方法|递等式')
_SCI_WORD = re.compile(r'科学(记|计)数法|有效数字|表示为|写成')


def c_sci_sup(q, ctx):
    """科学记数法 ×10ⁿ 被拍平成 ×10x（§106 的入库防线）。

    这条**不是坏题**，命中就当场改成上标放行（sev=0 + patch），别往池外踢。
    四条排除必须留全，否则会大面积误伤真乘法：
      ×1003 / ×100 / ×101 / ×1000  —— 指数位以 0 开头，是真乘法或小学口算
      4×100米接力赛 / 100人×10天     —— ×10ⁿ 后面直接跟单位
      0.45×101=                     —— 小学（三～六年级）口算题
      系数不在 [1,10) 且题面不提科学记数法 —— 语境不确定，不动
    """
    st = q["stem"] or ""
    op = q["options"] or ""
    an = q["answer"] or ""
    al = q["analysis"] or ""
    txt = " ".join([st, op, an])
    ms = _SCI_A.findall(txt)
    if not ms:
        return None
    if any(x.startswith("0") for x in ms):
        return None
    if _SCI_UNIT.search(txt):
        return None
    if _SCI_CALC.search(st) and (q.get("_grade") or "").startswith(("三", "四", "五", "六")):
        return None
    coefs = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?)\s*×\s*10' + r'\d', txt)]
    good = all(1 <= x < 10 for x in coefs) if coefs else False
    nopt = len(re.findall(r'×\s*10\d', op))
    if not (good or _SCI_WORD.search(st)):
        return None
    if not (len(ms) >= 2 or _SCI_WORD.search(st) or nopt >= 2):
        return None

    def fx(t):
        return _SCI_A.sub(lambda m: '×10' + m.group(1).translate(_SCI_CP), t) if t else t

    ns, no, na, nl = fx(st), fx(op), fx(an), fx(al)
    if (ns, no, na, nl) == (st, op, an, al):
        return None
    n = sum(len(_SCI_A.findall(x or "")) for x in (st, op, an, al))
    return {"detail": "科学记数法 ×10ⁿ 拍平 %d 处，已改上标放行" % n,
            "sev": 0,
            "patch": {"stem": ns, "options": no, "answer": na, "analysis": nl}}


_ANL_SRC = re.compile(r'[（(]\s*20\d\d\s*[·・.]')
_ANL_TRIM = re.compile(r'^(【题组[^】]*】|【变式[^】]*】|【例[^】]*】|\d+[．.、]|【IMG:[^】]*】)\s*$')


def c_anl_swallow(q, ctx):
    """解析尾部吞了下一题（§115 的入库防线）。

    判据：analysis 里出现第二个题源标记「（20XX·」，且位置 >40。
    位置闸必须有 —— 解析开头本来就是「（2023·全国·…）本题考查…」，卡在开头会全砍。

    **整题拦截**（sev=1，不出池之外没有第二条路）：解析被砍了一半、尾部还吞进了下一题，
    这道题的讲解本身已经不完整，截断保留下来的只是半截解析。宁可少一道，不留半截。
    被吞掉的那道下一题**不恢复** —— 要恢复得重建 seq、重挂图映射，不在入库闸里做。
    """
    al = q["analysis"] or ""
    m = _ANL_SRC.search(al)
    if not m or m.start() < 40:
        return None
    return "解析尾部吞了下一题（第 %d 字处出现第二个题源标记），整题拦截" % m.start()


# ============ D667 巡检判据（R18–R21，gate=0 只记 warn flag，不出池） ============
# 来源：用户连续报错的 #1268671 / #1283472 / #1947384 / #1889835 / #1901479。
# 这几类在旧判据下质量分仍是 100，必须单独巡检；默认不进闸，避免一次改动改变组卷池。
_FORMULA_BLANK_PATS = (
    re.compile(r"[＝=]\s*[，,；;]"),                       # 「③ ＝ ；」「∴ab = ,」
    re.compile(r"[（(]\s*[A-Za-z]\s*[，,]\s*[）)]"),      # 「设点 A（a，）」
    re.compile(r"[＝=]\s*[）)]"),                         # 「＝）」
)
_FLAT_TABLE_ROW = re.compile(
    r"^(?:[A-Za-z]|x|y|t|T)\s+"
    r"(?:[﹣\-−]?\d+(?:\.\d+)?|…|\.\.\.)"
    r"(?:\s+[﹣\-−]?\d+(?:\.\d+)?|\s+…|\s+\.\.\.){4,}$")
_WM_CACHE = {}


def _wm_ref(q, fn):
    """文件 MD5 是否命中机构水印/广告黑名单（按 rid+fn 缓存，避免重复读盘）。"""
    key = (str(q.get("resource_id") or ""), fn)
    if key not in _WM_CACHE:
        try:
            import imgkind
            p = os.path.join(MEDIA, key[0], fn)
            with open(p, "rb") as f:
                _WM_CACHE[key] = hashlib.md5(f.read()).hexdigest() in imgkind._WM_MD5
        except (OSError, ImportError):
            _WM_CACHE[key] = False
    return _WM_CACHE[key]


def r18_formula_blank(q, ctx):
    """题干/解析里分式或根号被抽空，等号后直接跟标点（#1268671 类）。"""
    for field in ("stem", "analysis"):
        s = q.get(field) or ""
        for pat in _FORMULA_BLANK_PATS:
            m = pat.search(s)
            if m:
                return "R18 %s 公式抽空：%s" % (field, s[max(0, m.start() - 12):m.end() + 12].replace("\n", " "))
    return None


def r19_table_flat(q, ctx):
    """题干 x/y 值表被拍平为连续两行数字（#1283472 类），应渲染成表格。"""
    s = q.get("stem") or ""
    if "|" in s or "<table" in s:
        return None
    lines = [(ln or "").strip() for ln in s.split("\n")]
    for i in range(len(lines) - 1):
        if _FLAT_TABLE_ROW.match(lines[i]) and _FLAT_TABLE_ROW.match(lines[i + 1]):
            return "R19 表格拍平：%s / %s" % (lines[i][:40], lines[i + 1][:40])
    return None


def r20_ad_img_ref(q, ctx):
    """题干/解析/图单仍指向机构水印或广告图（D508W/D548/D666 同族）。"""
    names = []
    for field in ("stem", "analysis"):
        names.extend(IMG_RE.findall(q.get(field) or ""))
    raw = q.get("images") or "[]"
    try:
        arr = json.loads(raw)
        if isinstance(arr, list):
            names.extend(str(x) for x in arr)
    except (ValueError, TypeError):
        names.extend(re.findall(r"[\w-]+\.(?:png|jpe?g)", raw))
    for fn in names:
        if _wm_ref(q, fn):
            return "R20 题干/解析/图单仍引用水印广告图：%s" % fn
    return None


def r21_img_squeeze(q, ctx):
    """宽扁插图被 D613 压成行内公式高度（#1889835/#1901479 类，需人工白名单或重裁）。"""
    names = set(IMG_RE.findall((q.get("stem") or "") + "\n" + (q.get("analysis") or "")))
    rid = str(q.get("resource_id") or "")
    for fn in names:
        try:
            from PIL import Image
            p = os.path.join(MEDIA, rid, fn)
            if not os.path.exists(p) or os.path.exists(os.path.splitext(p)[0] + ".wmf") \
                    or os.path.exists(os.path.splitext(p)[0] + ".emf"):
                continue
            with Image.open(p) as im:
                w, h = im.size
            # 收紧到 #1889835(701×167)/#1901479(1026×326) 附近的多对象插图窗口，
            # 避免 4% 的宽公式条全进复核队列（0.46% 命中，作为人工确认候选）
            if 650 <= w <= 1100 and 140 <= h <= 340 and 3.0 <= w / float(h) <= 4.3:
                return "R21 宽幅插图可能被压成行内公式（%s %dx%d）" % (fn, w, h)
        except (OSError, ImportError, ValueError, ZeroDivisionError):
            continue
    return None


STRUCTURAL = [
    ("Q01", "empty_stem", "题干为空或过短", c_empty_stem, 1),    ("Q02", "relic_stem", "题干是解析残片", c_relic_stem, 1),
    ("Q03", "ans_is_stem", "答案就是题干", c_ans_is_stem, 1),
    ("Q04", "fffd", "题干字体塌陷", c_fffd, 1),
    ("Q05", "mix_opt", "选项混进题干", c_mix_opt, 1),
    ("Q06", "opt_bad", "选择题选项缺失", c_opt_bad, 1),
    ("Q07", "img_missing", "题干图文件缺失", c_img_missing, 1),
    ("Q08", "stem_tail_open", "题干悬空结尾", c_stem_tail_open, 2),
    ("Q09", "footer", "题干残留页脚水印", c_footer, 2),
    ("Q10", "stem_long", "题干超长（含材料/下一题）", c_stem_long, 2),
    ("Q11", "stem_next_q", "题干吞进下一题", c_stem_next_q, 1),
    ("Q12", "ans_empty_bracket", "答案只有空括号", c_ans_empty_bracket, 2),
    ("Q13", "analysis_mixed", "解析混入后续题", c_analysis_mixed, 2),
    ("Q14", "missing_script", "变量后数字未标上标", c_missing_script, 2),
    ("Q15", "bare_stem", "题干只剩指令/分值行", c_bare_stem, 1),
    ("Q16", "stem_ans_block", "题干混入答案区", c_stem_ans_block, 2),
    ("Q17", "stem_tail_title", "题干尾行栏目名", c_stem_tail_title, 1),
    ("Q18", "sci_sup", "科学记数法 ×10ⁿ 未上标", c_sci_sup, 0),
    ("Q19", "anl_swallow", "解析尾部吞了下一题", c_anl_swallow, 1),
    ("Q20", "ans_leak", "题干写着解法收尾语（答案泄漏）", c_ans_leak, 1),
    ("Q21", "stem_has_ans", "题干尾部就是答案值", c_stem_has_ans, 1),
    ("Q22", "img_head", "IMG 标记断头未闭合", c_img_head, 0),
    ("Q23", "stem_garbled", "公式/上下标抽取残缺", c_stem_garbled, 1),
    ("Q29", "opt_stack", "选项图堆题干（4 图堆 stem 尾 + 空标签行）", c_opt_stack, 0),
    ("Q30", "opt_resid", "选项尾部混入解析/卷头残文", c_opt_resid, 2),
    ("Q31", "exp_flat", "幂次上标平铺（语义识别）", c_exp_flat, 2),
    ("Q32", "line_break", "变量字母换行塌陷（语义识别）", c_line_break, 2),
    ("Q33", "stem_pure_shell", "题干纯空壳残片（正文丢失）", c_stem_pure_shell, 2),
    # 2026-12-29 解析入库防同类问题（P1）：全部 sev=1 进 gate，入库当场出池
    ("Q37", "ans_img_only", "答案纯图片（无文本可判分）", c_ans_img_only, 1),
    ("Q38", "ans_placeholder", "答案占位（见解析/见详解/略等）", c_ans_placeholder, 1),
    ("Q39", "choice_ans_bad", "选择/多选/判断答案形态异常", c_choice_ans_bad, 1),
    ("Q40", "fill_subparts", "填空题题干含 (1)(2) 多小问", c_fill_subparts, 1),
    ("Q41", "solve_blank", "解答题题干含填空线", c_solve_blank, 1),
    ("Q42", "page_leak", "题干/选项混入页码页脚", c_page_leak, 1),
    ("Q43", "split_or_next_q", "题干混入下一题/分卷标记", c_next_split, 1),
]


def check_q(q):
    """单题判据（纯函数，不碰库）。返回 [(flag, sev, detail), ...]"""
    ctx = {}
    out = []
    for _code, flag, _cn, fn, sev in STRUCTURAL:
        try:
            d = fn(q, ctx)
        except Exception:
            d = None
        if not d:
            continue
        if isinstance(d, tuple):
            detail, sev2 = d
        elif isinstance(d, dict):
            detail, sev2 = d.get("detail", ""), d.get("sev", sev)
        else:
            detail, sev2 = d, sev
        out.append((flag, sev2, detail))
    return out


# ==================== 语义类判据里的「本文件实现」两条 ====================

FRAG_LINE_RE = re.compile(u"^[\\s　]*((?:[0-9][\\s　]*){1,4})$")
LOOSE_LET_RE = re.compile(u"(?:[A-Z][\\s　]+){1,}[A-Z]")


def r01_frag(q, ctx):
    """R01：版面抽取把角标/公式压成孤立的「1 1 1」数字行。
    判据收紧到两条同时成立，误杀率才压得住：
      ① 题干里存在整行只有 1~4 个单数字的行（碎片行）
      ② 题干里存在「A B C」这类空格分隔的单大写字母串（公式本来带下标，被抽断了）
    正常表格题只有数字行、没有断字母；只有数字行没有断字母的也不动。
    注意：这条与 issue_scan.py 的 py_frag_111 不是一回事（那条只看碎片行），别合并。
    """
    stem = q.get("stem") or ""
    if not stem:
        return False
    lines = [l.strip() for l in stem.split(u"\n")]
    if not any(FRAG_LINE_RE.match(l) for l in lines):
        return False
    return bool(LOOSE_LET_RE.search(stem))


def r06_suspect(q, ctx):
    """R06：题干配图里印着答案（成片红字）。只做像素判据、不做 OCR，只标记不出池。"""
    rid = q.get("resource_id")
    stem = q.get("stem") or ""
    if not stem or "【IMG:" not in stem:
        return None
    for fn in IMG_RE.findall(stem)[:3]:
        pic = os.path.join(MEDIA, str(rid), fn)
        if not os.path.exists(pic):
            continue
        v = _red_answer_in(pic)
        if not v:
            continue
        rr, bc, cut = v
        if rr >= 10 and bc >= 25 and cut and cut >= 0.30:
            return "题干图 %s 有成片红字（红块 %d / 黑块 %d / 最低位置 %.2f），像是答案或解析" % (
                fn, rr, bc, cut)
    return None


_cv = None


def _cv_backend():
    """cv2/numpy 懒加载：没装也不该把入库卡死"""
    global _cv
    if _cv is None:
        try:
            import numpy, cv2
            _cv = (numpy, cv2)
        except Exception:
            _cv = False
    return _cv


def _red_answer_in(pic):
    """图里有没有成片红字（答案/解析印刷常用红色）。返回 (红字数块, 黑字数块, 红字最低位置)"""
    nm = _cv_backend()
    if not nm:
        return None
    np, cv2 = nm
    try:
        buf = np.fromfile(pic, dtype=np.uint8)
        im = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    except Exception:
        return None
    if im is None:
        return None
    H, W = im.shape[:2]
    if H < 300 or W < 500 or W * H > 4.0e7:
        return None
    sc = 700.0 / W
    im = cv2.resize(im, (700, max(1, int(H * sc))))
    b, g, r = im[:, :, 0].astype(np.int16), im[:, :, 1].astype(np.int16), im[:, :, 2].astype(np.int16)
    red = ((r > 130) & (g < 90) & (b < 90) & (r - g > 55) & (r - b > 55)).astype(np.uint8)
    blk = ((r < 120) & (g < 120) & (b < 120)).astype(np.uint8)
    if red.sum() == 0:
        return (0, 0, None)
    n, lab, stats, cen = cv2.connectedComponentsWithStats(red, 8)
    cnt, ymax, hh = 0, 0, im.shape[0]
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if h < 6 or h > 42 or w < 3 or w > 60 or a < 12 or a > 900 or w > h * 3:
            continue
        cnt += 1
        ymax = max(ymax, y + h)
    nb, lb, sb, cb = cv2.connectedComponentsWithStats(blk, 8)
    bcnt = 0
    for i in range(1, nb):
        x, y, w, h, a = sb[i]
        if h < 6 or h > 42 or w < 3 or w > 60 or a < 12 or a > 900 or w > h * 3:
            continue
        bcnt += 1
    return (cnt, bcnt, (ymax / hh) if hh else None)


def r13_footer(q, ctx):
    """R13：整道题就是页脚「第 页，共 页 2 24」——不是题，是版面噪声。
    判据要求题干去掉页脚与图标记后几乎不剩东西（≤8 字），避免误杀正文提到页码的正常题。"""
    stem = q.get("stem") or ""
    if not stem:
        return False
    ss = stem.replace("\n", " ").strip()
    if not re.search(u"第\\s*[0-9一二三四五六七八九十]*\\s*页\\s*[，,]?\\s*共\\s*[0-9]*\\s*页", ss):
        return False
    core = re.sub(u"【IMG:[^】]+】", "", ss)
    core = re.sub(u"第\\s*[0-9一二三四五六七八九十]*\\s*页\\s*[，,]?\\s*共\\s*[0-9]*\\s*页[0-9 ]*", "", core)
    core = re.sub(u"[\\s，,。、：:．.\\-—_/／（）()]+", "", core)
    return len(core) <= 8


# ==================== 注册表 ====================

REG_COLS = ("code", "flag", "sev", "scope", "gate", "py_filter", "name", "fix_policy")


def ensure_registry(conn):
    """补齐 qa 需要的列。只加列、不改旧列，issue_scan.py 照旧能写。"""
    conn.execute("""CREATE TABLE IF NOT EXISTS issue_registry(
        code TEXT PRIMARY KEY, name TEXT, desc TEXT, judge_sql TEXT, py_filter TEXT,
        fix_policy TEXT, status TEXT, last_count INTEGER, last_scan_at TEXT, last_pool INTEGER)""")
    have = {r[1] for r in conn.execute("PRAGMA table_info(issue_registry)")}
    for col, ddl in (("flag", "TEXT"), ("sev", "INTEGER"), ("scope", "TEXT"), ("gate", "INTEGER DEFAULT 0")):
        if col not in have:
            conn.execute("ALTER TABLE issue_registry ADD COLUMN %s %s" % (col, ddl))


def _structural_rows():
    """把 Q01–Q13 摊成注册表行；flag 沿用旧 flag 名，历史数据不用翻译。
    py_filter 填的是本文件里判据函数的真实名字（load_policy 按名字解析，拼错直接炸）。"""
    return [(code, flag, sev, name, fn.__name__) for code, flag, name, fn, sev in STRUCTURAL]


# 语义类的 flag/严重度/学科门。函数名仍指 issue_scan.py 里的真实函数（R06/R13 指本文件）。
SEMANTIC_SEED = [
    # code, flag, sev, scope, gate, py_filter
    ("R01", "issue_r01", 1, "数学|物理|化学|科学", 1, "r01_frag"),
    ("R02", "issue_r02", 1, None, 1, "py_r02_hold"),
    ("R03", "issue_r03", 1, None, 0, "py_r03_exact"),
    ("R04", "issue_r04", 1, None, 1, "py_ana_dup"),
    ("R05", "issue_r05", 1, None, 1, "py_notice_line"),
    ("R06", "issue_r06_suspect", 2, None, 1, "r06_suspect"),
    ("R07", "issue_r07", 1, None, 1, "py_r07_tail"),
    ("R08", "issue_r08", 1, None, 0, "py_always"),
    ("R09", "issue_r09", 1, None, 1, "py_r09_stem_onlyopt"),
    ("R12", "issue_r12_dup", 1, None, 1, ""),
    ("R13", "issue_r13", 1, None, 1, "r13_footer"),
    ("R15", "issue_r15", 1, None, 0, "py_always"),
    ("R16", "issue_r16", 2, None, 0, "py_always"),
    # 跨卷答案一致性与完整性（Q34 进闸、Q35/Q36 只做全量巡检口径，gate=0 不灌库）
    # fn 为空：这几条判据不吃单题函数，由 audit 末尾的 _consistency_findings 按卷算。
    ("Q34", "ans_conflict", 2, None, 1, ""),
    ("Q35", "no_analysis", 2, None, 0, ""),
    ("Q36", "no_kp", 2, None, 0, ""),
    # R17 使用数据反馈（gate=0 只巡检）：报错 q_report + 作答错误率。
    # 现库 answers 仅 298 条（39 场考试 / 11 用户），样本不足，先接入口待数据积累。
    ("R17", "usage_feedback", 2, None, 0, ""),
    # D667 巡检（gate=0 只打 warn，不出池；针对解析抽空/表格拍平/水印图/插图误压）
    ("R18", "formula_blank", 2, "数学|物理|化学|科学", 0, "r18_formula_blank"),
    ("R19", "table_flat", 2, "数学|物理|化学|科学", 0, "r19_table_flat"),
    ("R20", "ad_img_ref", 2, None, 0, "r20_ad_img_ref"),
    ("R21", "img_squeeze", 2, None, 0, "r21_img_squeeze"),
]


def seed(conn):
    """播种/校正注册表（幂等）。只动 qa 管的这些列，不碰 last_count 等巡检记录。"""
    ensure_registry(conn)
    n = 0
    for code, flag, sev, name, fn_name in _structural_rows():
        conn.execute("""INSERT INTO issue_registry(code,name,flag,sev,gate,py_filter,status)
                        VALUES(?,?,?,?,1,?,'结构判据')
                        ON CONFLICT(code) DO UPDATE SET
                          name=excluded.name, flag=excluded.flag, sev=excluded.sev,
                          gate=1, py_filter=excluded.py_filter""",
                     (code, name, flag, sev, fn_name))
        n += 1
    for code, flag, sev, scope, gate, fn in SEMANTIC_SEED:
        cur = conn.execute("SELECT 1 FROM issue_registry WHERE code=?", (code,)).fetchone()
        if cur:
            conn.execute("UPDATE issue_registry SET flag=?, sev=?, scope=?, gate=? WHERE code=?",
                         (flag, sev, scope, gate, code))
            # fn=None 表示「这个代码的判据函数不归 qa 管」，别把人家原来的 py_filter 抹掉
            if fn is not None:
                conn.execute("UPDATE issue_registry SET py_filter=? WHERE code=?", (fn, code))
        else:
            conn.execute("""INSERT INTO issue_registry(code,name,desc,py_filter,flag,sev,scope,gate)
                            VALUES(?,?,?,?,?,?,?,?)""",
                         (code, code, "", fn or "", flag, sev, scope, gate))
        n += 1
    conn.commit()
    return n


class PolicyError(RuntimeError):
    """注册表里登记了 py_filter，但代码里找不到这个函数——宁可炸，不要静默漏判。"""


def _resolve(name, owner):
    """按名字找判据函数；返回适配器（统一成吃 q 的形态）。"""
    if not name:
        return None
    if name in globals():
        return globals()[name]
    if owner == "issue" and name in _issue_filters():
        fn = _issue_filters()[name]

        def _adapted(q, ctx, _f=fn):
            return _f(q.get("stem"), q.get("answer"), q.get("analysis"))
        return _adapted
    raise PolicyError("issue_registry.py_filter=%r 解析不到函数（qa / tools\\issue_scan.FILTERS 都没有）" % name)


_IF = None


def _issue_filters():
    r"""tools\issue_scan.py 的 FILTERS，懒加载一次。"""
    global _IF
    if _IF is None:
        import sys
        tools = os.path.join(ROOT, "tools")
        if tools not in sys.path:
            sys.path.insert(0, tools)
        import issue_scan
        _IF = dict(issue_scan.FILTERS)
    return _IF


def load_policy(conn, gate=True):
    """读注册表 → [{code, flag, sev, scope, fn, cn}]。gate=True 只取进闸的。
    fn 可能是 None（R12 这类判据不吃单题函数，由 audit 自己按卷算）。

    注册表里整条缺行时（老备份、刚 restore 的库）用代码里的默认值兜底——
    判据不能因为一张表没同步就凭空消失，那样是静默漏判。
    """
    ensure_registry(conn)
    sql = "SELECT code,flag,sev,scope,gate,py_filter,name FROM issue_registry"
    if gate:
        sql += " WHERE gate=1"
    out, seen = [], set()
    for code, flag, sev, scope, _gate, fn_name, name in conn.execute(sql + " ORDER BY code"):
        out.append({
            "code": code,
            "flag": flag or code.lower(),
            "sev": sev if sev is not None else 1,
            "scope": re.compile(scope) if scope else None,
            "fn": _resolve(fn_name, "issue" if code[0] == "R" else "q"),
            "cn": name or code,
        })
        seen.add(code)
    for code, flag, cn, fn, sev in STRUCTURAL:
        if code not in seen:
            out.append({"code": code, "flag": flag, "sev": sev, "scope": None,
                        "fn": fn, "cn": cn})
    for code, flag, sev, scope, g, fn_name in SEMANTIC_SEED:
        if code in seen or (gate and not g):
            continue
        out.append({"code": code, "flag": flag, "sev": sev,
                    "scope": re.compile(scope) if scope else None,
                    "fn": globals().get(fn_name) if fn_name else None,
                    "cn": code})
    out.sort(key=lambda p: p["code"])
    return out


# ==================== 四个接口 ====================

def audit(conn, rid, gate=True, families=("Q", "R")):
    """逐题判定，返回 Findings（不写库）。

    families：'Q' 结构判据 / 'R' 语义判据。入库时按两个开关分开控制，
    分开传是为了让 qgate_on=0 时仍能只跑语义闸（反之亦然）。
    """
    rows = conn.execute("""SELECT id, resource_id, seq, qtype, stem, options, answer, analysis,
                                  points, has_answer, pickable
                           FROM questions WHERE resource_id=? ORDER BY seq, id""", (rid,)).fetchall()
    if not rows:
        return []
    subj, grade = "", ""
    r = conn.execute("SELECT subject, grade FROM resources WHERE id=?", (rid,)).fetchone()
    if r:
        subj = r[0] or ""
        grade = r[1] or ""
    policy = [p for p in load_policy(conn, gate=gate)
              if not families or (p["code"][0] in families)]
    findings = []
    for row in rows:
        q = dict(row)
        # 判据要按学科分流（语文英语的材料合并 vs 数学卷真吞题）
        q["_subject"] = subj
        q["_grade"] = grade
        for p in policy:
            if not p["fn"]:
                continue
            if p["scope"] and not p["scope"].search(subj or ""):
                continue
            try:
                d = p["fn"](q, {})
            except PolicyError:
                raise
            except Exception:
                d = None
            if not d:
                continue
            f = _to_finding(q, p, d)
            if f:
                findings.append(f)
    findings.extend(_dup_findings(rows, rid, policy))
    findings.extend(_consistency_findings(conn, rows, rid, policy))
    return findings


def _r07_recover(q):
    """R07 先说一句公道话：选项可能在原卷上是文字、只是这一版解析器漏抓了。
    能补回来就当场补、放行，别把一道本来能救的题挡在池外。"""
    try:
        import review_kit
        r = review_kit.options_from_pdf({
            "id": q["id"], "resource_id": q["resource_id"], "stem": q["stem"],
            "analysis": q["analysis"], "answer": q["answer"]})
    except Exception:
        return None
    return (r or {}).get("options") or None


def _to_finding(q, p, d):
    if p["code"] == "R07":
        # R07 的定义是「尾部括号 + 库里没有选项 + 答案是单个字母」。
        # 旧闸只看前两个条件，全库会误判 52,963 条 options 齐全的题（2026-12-12 普查），
        # 入库时把好题整卷挡在池外。registry 的 judge_sql 本来就写了这个条件，这里补回来。
        if (q.get("options") or "[]") not in ("", "[]"):
            return None
        got = _r07_recover(q)
        if got:
            return {"qid": q["id"], "rid": q["resource_id"], "flag": "issue_r07_fixed", "sev": 0,
                    "detail": "R07 入库时从原卷文本层补回 4 个选项（曾漏抓）",
                    "patch": {"options": got}}
    detail, sev, patch = "", p["sev"], None
    if isinstance(d, tuple):
        detail, sev = d[0], d[1]
    elif isinstance(d, dict):
        detail = d.get("detail", "")
        sev = d.get("sev", sev)
        patch = d.get("patch")
    elif isinstance(d, str):
        detail = d
    if not detail:
        detail = "%s %s（入库闸）" % (p["code"], p["cn"]) if p["code"][0] == "R" else p["cn"]
    if p["code"] == "R06" and detail:
        detail = "R06 入库复核：" + detail
    return {"qid": q["id"], "rid": q["resource_id"], "flag": p["flag"],
            "sev": sev, "detail": detail, "patch": patch}


def _dedupe_key(stem, options):
    """R12 卷内重复题的键：题干 + 选项，去空格与换行（与 2026-12-12 之前的实现逐字相同，
    故意不走 normalize.stem_key——这里比的是「同一页被读了两遍」，不是题型指纹）。"""
    k1 = (stem or "").replace(" ", "").replace("\n", "")
    k2 = (options or "").replace(" ", "").replace("\n", "")
    return k1, k2


def _dup_findings(rows, rid, policy):
    p = next((x for x in policy if x["code"] == "R12"), None)
    if not p:
        return []
    seen, out = {}, []
    for row in rows:
        k = _dedupe_key(row["stem"], row["options"])
        if len(k[0]) < 12:
            continue
        if k in seen:
            out.append({"qid": row["id"], "rid": rid, "flag": p["flag"], "sev": p["sev"],
                        "detail": "R12 卷内重复题（与本卷前面某题逐字相同，已出池）", "patch": None})
        else:
            seen[k] = row["id"]
    return out


# ---- Q34 / 冲突清单共用的「答案等价键」 ------------------------------------
# 只抹平排版差异（空白、全半角标点、末尾句读），用于「同指纹跨卷答案是否同一个」的
# 分组计票；绝不用它改写 questions.answer。含图片标记的答案一律原样保留：不同卷的
# 图文件名不同 ≠ 图片内容相同，合并会把真分歧误判成假分歧，必须留给人工看图。
_ANS_EQ_TRANS = {ord(u'（'): u'(', ord(u'）'): u')', ord(u'：'): u':',
                 ord(u'；'): u';', ord(u'，'): u',', ord(u'。'): u'.',
                 ord(u'．'): u'.', ord(u'、'): u','}
_ANS_EQ_TAIL = '.,;:'


def norm_answer(s):
    """答案等价键：排版差异归一，图片答案不动。Q34 与 volume_health.conflicts 共用。"""
    s = s or ''
    if IMG_RE.search(s):
        return s.strip(' ')
    return _flat(s).translate(_ANS_EQ_TRANS).strip(_ANS_EQ_TAIL)


def _chunks(xs, n=400):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def _usage_findings(conn, qmap, rid, p):
    """R17 使用数据反馈：报错(q_report) 或高错题率(answers) 的在池题只留痕、不出池。

    阈值保守：至少 2 次有效作答且错误率 >= 0.5，或任意一条未处理报错。
    样本量极小时不会凭一次做错就判坏题；gate=0，入库闸不跑这条。
    """
    ids = [qid for qid, q in qmap.items()
           if q.get("has_answer") == 1 and q.get("pickable") == 1]
    if not ids:
        return []
    stat, rep = {}, {}
    for ch in _chunks(ids):
        ph = ",".join("?" * len(ch))
        for qid, n, bad in conn.execute(
                """SELECT question_id, COUNT(*) n,
                          SUM(CASE WHEN verdict='wrong' THEN 1 ELSE 0 END) bad
                   FROM answers WHERE verdict IN ('right','wrong') AND question_id IN (%s)
                   GROUP BY question_id""" % ph, ch):
            stat[qid] = (n, bad or 0)
        for qid, n in conn.execute(
                'SELECT qid,COUNT(*) FROM q_report WHERE qid IN (%s) GROUP BY qid' % ph, ch):
            rep[qid] = n
    out = []
    for qid in ids:
        n, bad = stat.get(qid, (0, 0))
        why = []
        if rep.get(qid):
            why.append('报错 %d 条' % rep[qid])
        if n >= 2 and bad * 1.0 / n >= 0.5:
            why.append('有效作答 %d 次、错 %d 次' % (n, bad))
        if why:
            out.append({"qid": qid, "rid": rid, "flag": p["flag"], "sev": p["sev"],
                        "detail": "R17 使用数据反馈：" + "；".join(why) + "（只巡检，不出池）",
                        "patch": None})
    return out


def _consistency_findings(conn, rows, rid, policy):
    """卷级后处理：跨卷答案一致性（Q34）+ 在池题完整性（Q35/Q36）+ 使用反馈（R17）。

    Q34 进闸（sev=2 只留痕、不出池）：同指纹在池题答案分歧时，给「少数派」那几题打标，
    供后期人工裁决，绝不自动改答案——自动按多数改写答案等于把口径交给运气。
    Q35/Q36 是 gate=0 的全量巡检口径，audit(gate=True) 的 policy 里不会出现，
    所以入库不会往 quality_flags 灌十几万条；只有 audit(gate=False) 的体检会看到。
    分组计票统一走 norm_answer()：只抹平排版差异，含【IMG:…】的答案不归一化，
    与 tools/volume_health.conflicts、flag_answer_conflicts、裁决台保持同一口径。
    """
    codes = {p["code"]: p for p in policy}
    if not (set(codes) & {"Q34", "Q35", "Q36", "R17"}):
        return []
    out = []
    qmap = {r["id"]: dict(r) for r in rows}
    if "R17" in codes:
        out.extend(_usage_findings(conn, qmap, rid, codes["R17"]))
    # 完整性：只对真正在池的题
    for qid, q in qmap.items():
        if not (q.get("has_answer") == 1 and q.get("pickable") == 1):
            continue
        if "Q35" in codes and not (q.get("analysis") or "").strip():
            p = codes["Q35"]
            out.append({"qid": qid, "rid": rid, "flag": p["flag"], "sev": p["sev"],
                        "detail": "Q35 在池题缺解析：考后讲评与漏洞分析无内容", "patch": None})
        if "Q36" in codes and (q.get("points") or "") in ("", "[]"):
            p = codes["Q36"]
            out.append({"qid": qid, "rid": rid, "flag": p["flag"], "sev": p["sev"],
                        "detail": "Q36 在池题缺知识点：无法按知识点统计与补练", "patch": None})
    # 答案一致性（临时库/老库可能没有 question_fp 表：没指纹就不猜冲突）
    if "Q34" not in codes or not qmap:
        return out
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='question_fp'").fetchone():
        return out
    p = codes["Q34"]
    fps = {}
    for ch in _chunks(list(qmap)):
        ph = ",".join("?" * len(ch))
        for x in conn.execute("SELECT qid,fp FROM question_fp WHERE qid IN (%s)" % ph, ch):
            fps[x[0]] = x[1]
    if not fps:
        return out
    byfp = {}
    for ch in _chunks(list(set(fps.values()))):
        ph = ",".join("?" * len(ch))
        for x in conn.execute(
                """SELECT f.fp, q.id, TRIM(COALESCE(q.answer,'')) a FROM question_fp f
                   JOIN questions q ON q.id=f.qid
                   WHERE f.fp IN (%s) AND q.has_answer=1 AND q.pickable=1""" % ph, ch):
            byfp.setdefault(x[0], []).append((x[1], norm_answer(x[2])))
    for qid, fp in fps.items():
        grp = byfp.get(fp) or []
        if len(grp) < 2:
            continue
        cnt = {}
        for _id, a in grp:
            cnt[a] = cnt.get(a, 0) + 1
        if len(cnt) < 2:
            continue
        raw_mine = (qmap[qid].get("answer") or "").strip()
        mine = norm_answer(raw_mine)
        top = max(cnt.values())
        if cnt.get(mine, 0) >= top:
            continue
        out.append({"qid": qid, "rid": rid, "flag": p["flag"], "sev": p["sev"],
                    "detail": "Q34 同题跨卷答案分歧：本卷答案 %r 占 %d 票，多数派 %d 票（待人工裁决）"
                              % (raw_mine[:30], cnt.get(mine, 0), top), "patch": None})
    return out


def ensure_table(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS quality_flags(
        qid INTEGER NOT NULL, rid INTEGER NOT NULL, flag TEXT NOT NULL,
        sev INTEGER NOT NULL, detail TEXT, detected_at TEXT, source TEXT,
        active INTEGER DEFAULT 1, PRIMARY KEY(qid, flag))""")
    conn.execute("CREATE INDEX IF NOT EXISTS ix_qf_rid ON quality_flags(rid)")
    conn.execute("CREATE INDEX IF NOT EXISTS ix_qf_flag ON quality_flags(flag, active)")


def save(conn, findings, source="qa"):
    """写 quality_flags（同题同 flag 覆盖），block 级（sev=1）当场出池。返回写入条数。"""
    if not findings:
        return 0
    ensure_table(conn)
    tn = _now()
    conn.executemany("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                        VALUES(?,?,?,?,?,?,?,1)
                        ON CONFLICT(qid,flag) DO UPDATE SET
                          sev=excluded.sev, detail=excluded.detail,
                          detected_at=excluded.detected_at, source=excluded.source, active=1""",
                     [(f["qid"], f["rid"], f["flag"], f["sev"], f["detail"], tn, source)
                      for f in findings])
    block = [(f["qid"],) for f in findings if f["sev"] == 1]
    if block:
        conn.executemany("UPDATE questions SET pickable=0 WHERE id=?", block)
    return len(findings)


def repair(conn, findings):
    """执行 Finding 自带的改写。目前只有 R07 补选项（从原卷文本层捞回 options）。"""
    n = 0
    for f in findings:
        p = f.get("patch")
        if not p:
            continue
        for k in ("stem", "options", "answer", "analysis"):
            v = p.get(k)
            if v is None:
                continue
            if k == "options" and not isinstance(v, str):
                v = json.dumps(v, ensure_ascii=False)
            conn.execute("UPDATE questions SET %s=? WHERE id=?" % k, (v, f["qid"]))
            n += 1
        if p.get("has_answer") is not None:
            # §D435：答案字段本来就是错的（抽成了栏目名），清空答案并把题改回待补
            conn.execute("UPDATE questions SET has_answer=? WHERE id=?", (int(p["has_answer"]), f["qid"]))
            n += 1
        if p.get("txt_reason"):
            # 只写原因、不动 txt_bad：txt_bad 是组卷闸，置 1 会把题踢出池
            conn.execute("UPDATE questions SET txt_reason=? WHERE id=?",
                         (p["txt_reason"], f["qid"]))
            n += 1
        if p.get("opts_bad"):
            # §103 的入库防线：选项含空项，打 opts_bad=1（组卷/抽题查询都认这一列）
            conn.execute("UPDATE questions SET opts_bad=1 WHERE id=?", (f["qid"],))
            n += 1
    return n


def apply(conn, rid, source="gate", families=("Q", "R"), close=False):
    """入库用的一步到位：judge → save → repair。返回 (block, warn, fixed)。

    close=True 时对该卷做一次闸门闭环（复算后出池 + 清本卷过期 flag）。
    """
    findings = audit(conn, rid, families=families)
    if not findings:
        if close:
            close_gate(conn, rids=[rid], apply_=True)
        return 0, 0, 0
    save(conn, findings, source=source)
    fixed = repair(conn, findings)
    block = sum(1 for f in findings if f["sev"] == 1)
    if close:
        close_gate(conn, rids=[rid], apply_=True)
    return block, len(findings) - block, fixed


# ==================== 闸门闭环（复算后出池 + 清过期 flag） ====================
# 出池口径：题面确实不可用（学生看到就是错的）。缺答案/缺上标/超长/页脚这类只标不出。
GATE_BLOCK = {
    'stem_next_q': (1,),        # 题干吞下一题（语英 sev2 是材料合并，不出池）
    'empty_stem': (1, 2),
    'ans_is_stem': (1, 2),
    'relic_stem': (1, 2),
    'ans_paper': (1, 2),        # 答案段冒充题目（扫描型）
    'issue_r01_frag': (1, 2),   # 公式碎片（扫描型）
    'dup_in_bank': (1, 2),      # 同题重复（扫描型）
    'same_src': (1,),           # 同源重复
    'stem_has_ans': (1,),       # 题干尾部就是答案（截不干净的才拦，能截的在 repair 里已修）
    'stem_garbled': (1,),       # 公式层/上下标抽取残缺、易错点条目冒充题干（D436）
    'ans_img_only': (1,),       # 答案纯图（无文本可判分）
    'ans_placeholder': (1,),    # 占位答案 见解析/见详解/略
    'choice_ans_bad': (1,),     # 选择/多选/判断答案异常
    'fill_subparts': (1,),      # 填空题夹带 (1)(2) 多小问
    'solve_blank': (1,),        # 解答题题干带填空线
    'page_leak': (1,),          # 题干/选项混入页码页脚
    'split_or_next_q': (1,),    # 题干混入下一题/分卷标记
}
# 可用 check_q 复算的（其余按扫描结论直接采信）
GATE_RECHECK = {'stem_next_q', 'empty_stem', 'ans_is_stem', 'relic_stem', 'stem_has_ans', 'stem_garbled',
                'ans_img_only', 'ans_placeholder', 'choice_ans_bad', 'fill_subparts', 'solve_blank',
                'page_leak', 'split_or_next_q'}
# 只标不出池，不进闭环
GATE_KEEP = {
    'answer_nulled', 'answer_missing', 'orig_unverified', 'answer_trimmed',
    'missing_script', 'issue_r15_multians', 'stem_long', 'mix_opt', 'footer',
    'ans_empty_bracket', 'stem_tail_open', 'issue_r06_block', 'issue_r07_block',
    'd264_reparse', 'answer_filled_d264', 'answer_rejected_d264', 'img_missing',
    'issue_r15_ans', 'issue_r09_stem_onlyopt', 'stem_ans_block', 'stem_tail_title',
    'bare_stem', 'sci_sup', 'img_head', 'exp_flat', 'line_break',
    'stem_pure_shell',
}


def _subject_map(conn):
    try:
        return {r[0]: (r[1] or '') for r in conn.execute("SELECT id, subject FROM resources")}
    except Exception:
        return {}


def close_gate(conn, rids=None, apply_=False, ledger=None, backup=True):
    """闸门闭环：①复算在池题，命中 block 判据的统一出池；②清掉已不再命中的过期 flag。

    rids 给定时只处理这些卷（入库收尾用）。默认 dry run。
    返回 dict：{'drop': [...], 'stale': [...], 'dropped': n, 'cleared': n}。
    """
    ensure_table(conn)
    smap = _subject_map(conn)
    where = ("SELECT id,resource_id,seq,stem,qtype,answer,analysis,options,has_answer "
             "FROM questions WHERE pickable=1")
    if rids:
        where += " AND resource_id IN (%s)" % ','.join(str(int(r)) for r in rids)

    # ① 实时复算 → 该出池的
    drop = []
    for r in conn.execute(where):
        d = dict(r)
        d['_subject'] = smap.get(d['resource_id'], '')
        for flag, sev, detail in check_q(d):
            allow = GATE_BLOCK.get(flag)
            if allow and sev in allow:
                drop.append((d['id'], d['resource_id'], flag, sev, detail or '', d['stem'] or ''))
                break

    # ② 过期 flag：复算不再命中的清 active
    stale = []
    fl = []
    q = ("SELECT f.qid,f.rid,f.flag,f.sev,q.stem,q.qtype,q.answer,q.analysis,q.options,"
         "q.resource_id,q.has_answer "
         "FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.active=1")
    if rids:
        q += " AND q.resource_id IN (%s)" % ','.join(str(int(r)) for r in rids)
    for r in conn.execute(q):
        f = r['flag']
        if f not in GATE_RECHECK:
            continue
        d = {'id': r['qid'], 'resource_id': r['resource_id'], 'seq': 0, 'stem': r['stem'],
             'qtype': r['qtype'], 'answer': r['answer'], 'analysis': r['analysis'],
             'options': r['options'], 'has_answer': r['has_answer'],
             '_subject': smap.get(r['resource_id'], '')}
        if f not in [x[0] for x in check_q(d)]:
            stale.append((r['qid'], r['rid'], f))
    for qid, rid, f in stale:
        fl.append((qid, rid, f))

    res = {'drop': drop, 'stale': stale, 'dropped': len(drop), 'cleared': len(stale)}
    if ledger:
        with open(ledger, 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.writer(fh)
            w.writerow([u'类型', u'题ID', u'卷ID', u'flag', u'sev', u'说明', u'题干'])
            for x in drop:
                w.writerow([u'出池', x[0], x[1], x[2], x[3], x[4][:60], x[5][:100].replace('\n', ' ')])
            for x in stale:
                w.writerow([u'清flag', x[0], x[1], x[2], '', u'复算不再命中', ''])

    if not apply_:
        return res

    at = _now()
    if drop and backup:
        conn.execute("CREATE TABLE IF NOT EXISTS _gate_close_bak(qid INTEGER PRIMARY KEY,rid INTEGER,"
                     "flag TEXT,old_pickable INTEGER,at TEXT)")
        conn.executemany("INSERT OR REPLACE INTO _gate_close_bak VALUES(?,?,?,1,?)",
                         [(x[0], x[1], x[2], at) for x in drop])
    for x in drop:
        conn.execute("UPDATE questions SET pickable=0 WHERE id=?", (x[0],))
    if stale and backup:
        conn.execute("CREATE TABLE IF NOT EXISTS _gate_flag_bak(qid INTEGER,flag TEXT,at TEXT,"
                     "PRIMARY KEY(qid,flag))")
        conn.executemany("INSERT OR REPLACE INTO _gate_flag_bak VALUES(?,?,?)",
                         [(x[0], x[2], at) for x in stale])
    conn.executemany("UPDATE quality_flags SET active=0 WHERE qid=? AND flag=?",
                     [(x[0], x[2]) for x in stale])
    conn.commit()
    return res


def report(conn):
    """按 flag 汇总（markdown），名字与处置从注册表读。"""
    ensure_registry(conn)
    names = {r[0]: (r[1], r[2]) for r in conn.execute(
        "SELECT flag, code, fix_policy FROM issue_registry WHERE flag IS NOT NULL")}
    rows = conn.execute("""SELECT f.flag, f.sev, COUNT(*) n,
                                  SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) inpool
                           FROM quality_flags f JOIN questions q ON q.id=f.qid
                           WHERE f.active=1 GROUP BY f.flag, f.sev ORDER BY n DESC""").fetchall()
    sev_name = {1: "block", 2: "warn", 0: "已修"}
    lines = ["| flag | 级别 | 命中 | 其中在池 | 判据 |", "|---|---|---|---|---|"]
    tot = 0
    for flag, sev, n, inpool in rows:
        code, _fix = names.get(flag, ("", ""))
        lines.append("| %s | %s | %d | %d | %s |" % (flag, sev_name.get(sev, sev), n, inpool or 0, code))
        tot += n
    lines.append("\n合计 %d 条标记" % tot)
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    conn = sqlite3.connect(DB, timeout=120)
    conn.row_factory = sqlite3.Row
    if "--seed" in sys.argv:
        print("注册表播种 %d 条" % seed(conn))
    elif "--policy" in sys.argv:
        for p in load_policy(conn, gate=False):
            print("%-5s %-20s sev=%s scope=%s" % (
                p["code"], p["flag"], p["sev"], p["scope"].pattern if p["scope"] else "-"))
    elif "--audit" in sys.argv:
        rid = int(sys.argv[sys.argv.index("--audit") + 1])
        fs = audit(conn, rid)
        print("卷 %d 命中 %d 条" % (rid, len(fs)))
        for f in fs[:40]:
            print("  #%d %-20s %s" % (f["qid"], f["flag"], f["detail"]))
    elif "--close" in sys.argv:
        led = None
        if "--ledger" in sys.argv:
            led = sys.argv[sys.argv.index("--ledger") + 1]
        res = close_gate(conn, ledger=led, apply_="--apply" in sys.argv)
        print("复算出池 %d 题；清过期 flag %d 条%s" % (
            res["dropped"], res["cleared"], "" if "--apply" in sys.argv else "（dry run）"))
    else:
        print(__doc__)
