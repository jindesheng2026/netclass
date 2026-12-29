# -*- coding: utf-8 -*-
"""qc_rules.py —— 题库统一质检规则单一事实源

合并 §1–§167 累积的几十族问题判据，归并成 4 组 40 条：
  A 组 文本卫生（可机械修）  T**
  B 组 结构（出池 / 改类型）  S**
  C 组 媒体（看图修 / 打标）  M**
  D 组 语义（只打标，需目视） D**

每条规则给出：code / name / group / sev / kind / judge / fix / src（来源节号）
kind:  auto=可机械修   out=出池   flag=只打标   type=改 qtype

历史教训中「已验证做不通」的宽判据一律不收录（短题干<10 字、行高比例、
`^` 通用当上标、`?` 四义单判、`##` 一刀切、只凭讲义骨架词判伪题等）。
"""
import re, json

# ---------------------------------------------------------------- 工具

IMG_RE = re.compile(r"【IMG:([^\】]{1,200})】")
IMGBAD_RE = re.compile(r"【IMG:(?![\s\S]{0,200}】)")
FOOT_PATTERNS = [
    # 第 N 页 共 M 页 / 共 M 页 / 第 N 页
    re.compile(r"第\s*\d{1,3}\s*页\s*[，,、]?\s*共\s*\d{1,3}\s*页"),
    re.compile(r"共\s*\d{1,3}\s*页\s*第\s*\d{1,3}\s*页"),
    re.compile(r"第\s*\d{1,3}\s*页\s*$"),
]
WM_RE = re.compile(r"(微信公众号[：:][^\n]{0,20}|扫码关注|93943383|初中同步资料请加微[信]?|更多小学初中资料联系微信?|小学初中同步课程联系微信?|同步课程联系)")
# 机构水印剥离锚点（§214.94）：只锚定机构号与完整引导句，不泛删正文“微信/QQ/资料/加微”
WM_NUM = re.compile(r"93943383")
WM_SENT = re.compile(r"(更多小学初中资料联系微信[：:]?\s*93943383\s*小学初中同步课程联系微信[：:]?\s*93943383|初中同步资料请加微[信]?\s*93943383|更多小学初中资料联系微信[：:]?\S*|小学初中同步课程联系微信[：:]?\S*|初中同步资料请加微[信]?\s*\S*)")
WM_FRAG = re.compile(r"(初中同步资料请加微[信]?|更多小学初中资料联系微信?[：:]?|小学初中同步课程联系微信?[：:]?|同步课程联系\S*)")
WM_PAGE = re.compile(r"第[\s\d]+页\s*共[\s\d]+页")
SECT_TAIL_RE = re.compile(r"\n\s*(【[^】\n]{2,12}】|[一二三四五六七八九十]+、[^\n]{2,20})\s*$")
NEXTQ_RE = re.compile(r"\n\s*(\d{1,2})\s*[．.、]\s*(?=\S)")
LEAK_RE = re.compile(r"(故答案为|故选[：:]|【答案】|【详解】|【分析】|【点评】|答案是|答[：:])")
LITERAL_SUB_RE = re.compile(r"[A-Za-z)]\s*[\u2080-\u2089]")
SCI_RE = re.compile(r"×\s*10\s*([\^\-\u207b\u2070-\u2079]{1,4}|[0-9]{1,3})")
SLASH_RE = re.compile(r"(?<![\\/])\\(?![a-zA-Z])")
CEDILLA_RE = re.compile(r"[¸ˇˆ´˝˚˜˘˙]")
DUP_SPACE_EQ = re.compile(r"\S\s+\S\s*=\s*\S*\s+\S")
OPT_PREFIX_RE = re.compile(r"(^|\n)\s*[A-D]\s*[．.、]")
# T19 选项尾押题卷名/密押族锚点（同批次押题预测卷页眉页脚串入末选项）
# 2026-12-20 并入 D7 题型目标题横幅残片锚点：【题型X/►题型/题型X/考点N/典例引领/基础过关练/能力提升练（§215.08）
T19_ANCHOR = re.compile(
    r"20\d{2}\s*年?\s*中考押题预测卷|中考押题预测卷|押题预测卷|终极密押|押题猜想|密押卷|押题卷"
    r"|【题型\s*[一二三四五六七八九十\d]|►题型|题型\s*[一二三四五六七八九十\d]+"
    r"|考点\s*\d+|典例引领|基础过关练|能力提升练")
# 截尾后残留下一题/模块信号 → 半截不可信，不剥（对点练习/题组/变式/【例/压轴题型/巩固训练/考点题型/小题）
T19_RESID = re.compile(r"对点练习|题组|分层提分|压轴题型|巩固训练|变式\s*\d|【例\s*\d|例\s*\d+【|考点题型|【小题")
# 根号塌陷：纯「数字 空格 数字」且无 √/°/单位/分数（2 2 / 3 2 / 4 3 类，√2/√3 拍平）
T19_FLAT_ROOT = re.compile(r"^\d+\s+\d+(\.\d+)?$")
T19_OPEN = "([{（【"
T19_UNIT = re.compile(r"[√°／/％%]|cm|米|厘米|毫米|个|人|元|克|吨|秒|分|度|°")
# T22 方程组/不等式组花括号 OMML 拍平：íî / ìï / ïí 连续成对（非单个拼音韵母）
T22_MOJI = re.compile(r"[ïîíì]{2,}")
def _moji_py_env(s, m):
    """乱码段前后紧邻 ASCII 字母 → 拼音词内（xííng 类），不算乱码。"""
    L = s[m.start() - 1] if m.start() > 0 else ""
    R = s[m.end()] if m.end() < len(s) else ""
    return L.isascii() and L.isalpha() and R.isascii() and R.isalpha()
def _moji_hit(*texts):
    for v in texts:
        if not v: continue
        for m in T22_MOJI.finditer(str(v)):
            if not _moji_py_env(str(v), m):
                return True
    return False

def _flat(s):
    return re.sub(r"\s+", "", s or "")

def _opts(q):
    o = q.get("options")
    if isinstance(o, str):
        try:
            o = json.loads(o)
        except Exception:
            o = []
    return o or []

def count_img(t):
    return len(IMG_RE.findall(t or ""))

def has_img_mark(t):
    return "【IMG:" in (t or "")

# ---------------------------------------------------------------- A 组 文本卫生

def t01_footer(q, ctx):
    st = q.get("stem") or ""
    for p in FOOT_PATTERNS:
        m = p.search(st)
        if m:
            return True, {"hit": m.group(0)[:30]}
    return False, None

def t02_volume_name(q, ctx):
    st = (q.get("stem") or "").rstrip()
    name = ctx.get("vname") or ""
    if len(name) < 6:
        return False, None
    tail = st[-40:].replace(" ", "")
    nm = name.replace(" ", "")
    if nm and nm[-14:] in tail:
        return True, {"hit": tail[-20:]}
    return False, None

def _wm_texts(q):
    """四字段水印检测文本：options 展平选项。"""
    yield "stem", q.get("stem") or ""
    yield "analysis", q.get("analysis") or ""
    yield "answer", q.get("answer") or ""
    opts = _opts(q)
    yield "options", " ".join(str(o or "") for o in opts)

def _wm_strip_text(s):
    """剥离单段文本内机构水印/页码残片，保留 IMG 占位；返回新文本。"""
    if not s:
        return s
    out = []
    for l in s.split("\n"):
        if WM_NUM.search(l) or WM_SENT.search(l):
            l = WM_PAGE.sub(" ", l)
            l = WM_SENT.sub(" ", l)
            l = WM_NUM.sub(" ", l)
            l = WM_FRAG.sub(" ", l)
            l = WM_PAGE.sub(" ", l)
            l = re.sub(r"\s*页\s*", " ", l)
            imgs = IMG_RE.findall(l)
            if IMG_RE.sub("", l).strip() == "":
                l = " ".join("【IMG:" + x + "】" for x in imgs)
        if IMG_RE.sub("", l).strip() or IMG_RE.search(l):
            out.append(l)
    return "\n".join(out)

def t03_watermark(q, ctx):
    for where, v in _wm_texts(q):
        m = WM_RE.search(v)
        if m:
            return True, {"where": where, "hit": m.group(0)[:30]}
    return False, None

def t04_sect_tail(q, ctx):
    st = q.get("stem") or ""
    m = SECT_TAIL_RE.search(st)
    if m:
        return True, {"hit": m.group(0).strip()[:24]}
    return False, None

def t05_leak(q, ctx):
    st = q.get("stem") or ""
    m = LEAK_RE.search(st)
    if m and m.start() >= 10:
        return True, {"hit": m.group(0)[:16], "at": m.start()}
    return False, None

def t06_next_q(q, ctx):
    st = q.get("stem") or ""
    for m in NEXTQ_RE.finditer(st):
        if m.start() >= 12 and m.group(1) in ("1", "2", "3"):
            return True, {"hit": st[m.start():m.start() + 24].replace("\n", " ")}
    return False, None

def t07_anl_next_q(q, ctx):
    an = q.get("analysis") or ""
    for m in NEXTQ_RE.finditer(an):
        if m.start() >= 30:
            return True, {"hit": an[m.start():m.start() + 24].replace("\n", " ")}
    return False, None

def t08_ans_is_stem(q, ctx):
    a = (q.get("answer") or "").strip()
    if len(a) < 8:
        return False, None
    if re.search(r"(下列|已知|如图|如图所|计算：|化简：|求值|解方程)", a) or len(a) > 40:
        return True, {"len": len(a), "head": a[:26]}
    return False, None

def t09_ans_chapter(q, ctx):
    a = (q.get("answer") or "")
    m = re.search(r"(第[一二三四五六七八九十]+[、章节]|[一二三四五六七八九十]+、\s*\S{2,12})", a)
    if m:
        return True, {"hit": m.group(0)[:20]}
    return False, None

def t10_fffd(q, ctx):
    # 2026-12-14 扩四字段：原来只查 stem+answer，留下 analysis 38 / options 64 在池内。
    # FFFD 是字形无 ToUnicode 造成的，sort=True 也救不回（§168.8），只能出池。
    n = sum((q.get(f) or "").count("\ufffd") for f in ("stem", "options", "answer", "analysis"))
    if n:
        return True, {"n": n}
    return False, None

def t11_img_head(q, ctx):
    # 2026-12-14 扩字段：断头标签不只出现在题干。全库 analysis 949 / answer 12 条，
    # 形态是【IMG:文件名. + 换行 + 正文 + 下一个【IMG:，即一个标签吞了后面整段文字。
    for f in ("stem", "analysis", "answer", "options"):
        v = q.get(f) or ""
        m = IMGBAD_RE.search(v)
        if m:
            return True, {"field": f, "tail": v[m.start():m.start() + 30]}
    return False, None

def t12_backslash(q, ctx):
    st = q.get("stem") or ""
    m = SLASH_RE.search(st)
    if m:
        return True, {"ctx": st[max(0, m.start() - 6):m.start() + 8]}
    return False, None

def t13_cedilla(q, ctx):
    st = q.get("stem") or ""
    m = CEDILLA_RE.search(st)
    if m:
        return True, {"ctx": st[max(0, m.start() - 6):m.start() + 8]}
    return False, None

def t14_literal_sub(q, ctx):
    st = q.get("stem") or ""
    m = LITERAL_SUB_RE.search(st)
    if m:
        return True, {"ctx": st[max(0, m.start() - 4):m.start() + 8]}
    return False, None

def t15_sci(q, ctx):
    st = q.get("stem") or ""
    m = SCI_RE.search(st)
    if m and not m.group(1).startswith(("^", "\u207b")):
        return True, {"hit": m.group(0)[:12]}
    return False, None

def t16_space_eq(q, ctx):
    st = q.get("stem") or ""
    m = DUP_SPACE_EQ.search(st)
    if m:
        return True, {"ctx": st[max(0, m.start() - 8):m.start() + 16]}
    return False, None

def t17_opt_prefix(q, ctx):
    if q.get("qtype") != "choice":
        return False, None
    for o in _opts(q):
        if OPT_PREFIX_RE.search(o or ""):
            return True, {"opt": (o or "")[:24]}
    return False, None

def t18_opt_noise(q, ctx):
    for o in _opts(q):
        t = (o or "").strip()
        if not t:
            return True, {"empty": True}
        if len(t) <= 2 and not re.search(r"[0-9A-Za-z\u4e00-\u9fa5①②③④⑤⑥⑦⑧⑨⑩]", t):
            if t == "/":  # 关系代词省略的标准选项（D. /）
                continue
            return True, {"opt": t}
    return False, None

def _t19_strip(t, opts, idx):
    """返回剥尾后的新选项；不可安全剥返回 None。纯文本，不碰文件系统。"""
    if not t:
        return None
    m = T19_ANCHOR.search(t)
    if not m:
        return None
    head = t[:m.start()]
    new = head.rstrip()
    # 尾随占位 IMG（卷名锚点前的图即占位档）
    while True:
        mi = re.search(r"\s*【IMG:[^\】]{1,200}】\s*$", new)
        if not mi:
            break
        new = new[:mi.start()].rstrip()
    new = re.sub(r"\s+页\s*$", "", new).rstrip()
    new = re.sub(r"\s+页\s+", " ", new)
    new = new.rstrip(" \n．.、，,：:；;")
    core = re.sub(r"[\s．.、，,：:；;（）()【】\[\]-—_π°]", "", IMG_RE.sub("", new))
    if not core or re.fullmatch(r"[A-D]", core):
        return None
    if T19_RESID.search(new):
        return None
    if re.search(r"ï|î|�", new):
        return None
    if new.endswith(T19_OPEN) or re.search(r"20\d{2}\s*年\s*$", new):
        return None
    if T19_FLAT_ROOT.match(IMG_RE.sub("", new).strip()) and not T19_UNIT.search(new):
        return None
    # 同构校验：主体类别与其他选项多数一致
    def _k(s):
        s2 = IMG_RE.sub("", s)
        if re.search(r"[①②③④⑤⑥⑦⑧⑨⑩]", s2): return "ord"
        if re.search(r"[0-9°√π.／/％%]", s2): return "num"
        if re.search(r"[\u4e00-\u9fa5]", s2): return "cn"
        return "other"
    def _ndig(s):
        return len(re.findall(r"\d+", IMG_RE.sub("", s)))
    others = [str(o) for i, o in enumerate(opts) if i != idx]
    if others:
        # 多数字塌陷：主体 ≥2 个数字，而其他选项多数 ≤1 数字
        if _ndig(new) >= 2 and all(_ndig(o) <= 1 for o in others):
            return None
        from collections import Counter
        maj = Counter(_k(o) for o in others).most_common(1)[0][0]
        if maj and _k(new) != maj:
            return None
    return new

def t19_opt_juan(q, ctx):
    if q.get("qtype") not in ("choice", "multi"):
        return False, None
    opts = _opts(q)
    for i, o in enumerate(opts):
        if T19_ANCHOR.search(str(o or "")) and _t19_strip(str(o or ""), opts, i) is not None:
            return True, {"opt": chr(65 + i), "hit": str(o)[:24]}
    return False, None

def t22_body_mojibake(q, ctx):
    """题干/选项含方程组花括号拍平乱码（íî/ìï 连续段），本体不可重建 → 出池。"""
    opts = _opts(q)
    if _moji_hit(q.get("stem"), *opts):
        return True, {"where": "stem/options"}
    return False, None

def t23_anl_mojibake(q, ctx):
    """仅解析含花括号拍平乱码：题目本体可读，留痕待另案，不自动出池。"""
    if _moji_hit(q.get("analysis")) and not _moji_hit(q.get("stem"), *_opts(q)):
        return True, {"where": "analysis"}
    return False, None

# ---------------------------------------------------------------- B 组 结构

Q_TYPES = ("choice", "fill", "solve", "judge", "multi", "calc")

def s01_empty_stem(q, ctx):
    st = _flat(q.get("stem"))
    if has_img_mark(q.get("stem")):
        return False, None
    if len(st) < 8:
        return True, {"len": len(st), "stem": (q.get("stem") or "")[:24]}
    return False, None

def s02_only_img(q, ctx):
    st = IMG_RE.sub("", q.get("stem") or "")
    if has_img_mark(q.get("stem")) and len(_flat(st)) < 4:
        return True, {"stem": (q.get("stem") or "")[:30]}
    return False, None

def s03_choice_no_opt(q, ctx):
    if q.get("qtype") == "choice" and len(_opts(q)) == 0:
        return True, {"stem": (q.get("stem") or "")[:30]}
    return False, None

def s04_fill_has_opt(q, ctx):
    if q.get("qtype") == "fill" and len(_opts(q)) >= 4:
        return True, {"n": len(_opts(q))}
    return False, None

def s05_dup_stem(q, ctx):
    return bool(ctx.get("dup_stem")), ({"dup": ctx.get("dup_stem")} if ctx.get("dup_stem") else None)

ANS_PLACEHOLDER = re.compile(r"^\s*(见试题解答内容|见解析|详见解析|答案见解析|略|同上|解答见解析|见详解)\s*$")
# 「（1）错误」「（1） ；（2） .」这类是判断题/多小问的统一答案壳，不是串题
ANS_SHELL = re.compile(r"^\s*(（\d）\s*[^\s；;]{0,6}\s*[；;]?\s*)+$")

def s06_ans_collapse(q, ctx):
    v = ctx.get("ans_collapse")
    if not v:
        return False, None
    if ANS_PLACEHOLDER.match(v):
        return False, None          # 解析版通用占位语，不是串题
    if ANS_SHELL.match(v) or len(_flat(v)) <= 10:
        return False, None          # 判断题/多小问的统一答案壳
    return True, {"val": (v or "")[:20]}

def s07_no_ans_no_anl(q, ctx):
    if not (q.get("answer") or "").strip() and not (q.get("analysis") or "").strip():
        return True, {"stem": (q.get("stem") or "")[:30]}
    return False, None

def s08_opt_lt2(q, ctx):
    if q.get("qtype") == "choice" and 0 < len(_opts(q)) < 2:
        return True, {"n": len(_opts(q))}
    return False, None

def s09_bad_qtype(q, ctx):
    if (q.get("qtype") or "") not in Q_TYPES:
        return True, {"qtype": q.get("qtype")}
    return False, None

def s10_stem_has_solution(q, ctx):
    st = q.get("stem") or ""
    if len(st) > 180 and re.search(r"(【解析】|【详解】|【分析】|解题思路|【思路点拨】|解[：:]|证明[：:])", st):
        return True, {"len": len(st)}
    return False, None

def t20_fig_label(q, ctx):
    # 旧版 FIG 标签：图在 data/media/<rid>/ 里，但 render_q 只认【IMG:，等于页面上图丢了
    for f in ("stem", "options", "answer", "analysis"):
        v = q.get(f) or ""
        if "【FIG:" in v:
            return True, {f: v.count("【FIG:")}
    return False, None

# ---------------------------------------------------------------- C 组 媒体

def m01_img_missing(q, ctx):
    miss = ctx.get("img_missing")
    if miss:
        return True, {"n": len(miss), "first": miss[0]}
    return False, None

def m02_img_small(q, ctx):
    # 只收「图标级」：宽高都 ≤16px 才可能是被压毁的配图；
    # 小学数学的横式碎片图（13x35、31x31）属正常渲染元素，不收。
    small = ctx.get("img_tiny")
    if small:
        return True, {"n": len(small), "first": small[0]}
    return False, None

def m03_img_big(q, ctx):
    # 像素大≠错误（手机拍照整页、长条公式图都会被渲染层缩到行宽）。
    # 「图片太大」的真实口径是 render 时的 em 分配，属渲染层判据（§158），此处不判。
    return False, None

def m04_img_stack(q, ctx):
    st = q.get("stem") or ""
    n = count_img(st)
    if n >= 4 and q.get("qtype") == "choice" and len(_opts(q)) == 0:
        return True, {"n": n}
    return False, None

# ---------------------------------------------------------------- D 组 语义

def d01_fig_nowhere(q, ctx):
    st = q.get("stem") or ""
    if re.search(r"(如图|下图|上图|图中|如图所)", st) and not has_img_mark(st):
        return True, {"stem": st[:40].replace("\n", " ")}
    return False, None

def d02_table_ref(q, ctx):
    st = q.get("stem") or ""
    if re.search(r"(如下表|见下表|表格中|统计表|频数分布表)", st) and not re.search(r"(【IMG:|<table|｜)", st):
        return True, {"stem": st[:40].replace("\n", " ")}
    return False, None

# ---------------------------------------------------------------- 规则表

RULES = [
    # code, name, group, sev, kind, judge, src
    ("T01", "题干残留页码页脚", "A", 2, "auto", t01_footer, "§页脚族"),
    ("T02", "题干尾部粘卷名", "A", 2, "auto", t02_volume_name, "§163"),
    ("T03", "题干残留公众号水印", "A", 2, "auto", t03_watermark, "§页字族"),
    ("T04", "题干尾部栏目名", "A", 2, "auto", t04_sect_tail, "§41,592 页字族"),
    ("T05", "题干泄答案/解析", "A", 1, "auto", t05_leak, "§1414 泄答案族"),
    ("T06", "题干吞下一题", "A", 1, "out", t06_next_q, "§167 块首题粘连"),
    ("T07", "解析尾部吞下一题", "A", 1, "auto", t07_anl_next_q, "§30 解析吞下一题"),
    ("T08", "答案里混题干", "A", 1, "auto", t08_ans_is_stem, "§117 答案残留题干"),
    ("T09", "答案粘章节标题", "A", 2, "auto", t09_ans_chapter, "§162 177 题"),
    ("T10", "字体塌陷 U+FFFD", "A", 1, "out", t10_fffd, "§符号字体损坏 40"),
    ("T11", "IMG 标记断头", "A", 1, "auto", t11_img_head, "§3,618 断头族"),
    ("T12", "残留反斜杠", "A", 2, "auto", t12_backslash, "§1,532 反斜杠"),
    ("T13", "cedilla 变音符", "A", 2, "auto", t13_cedilla, "§494 cedilla"),
    ("T14", "字面下标残留", "A", 2, "auto", t14_literal_sub, "§4,918 字面上下标"),
    ("T15", "科学记数法未上标", "A", 2, "auto", t15_sci, "§2,771 科学记数法"),
    ("T16", "分式拍平空位", "A", 2, "flag", t16_space_eq, "§23,888 拍平分式"),
    ("T17", "选项保留 A．前缀", "A", 2, "auto", t17_opt_prefix, "§选项拆分"),
    ("T18", "选项空/噪声项", "A", 1, "out", t18_opt_noise, "§396 选项丢失"),
    ("T19", "选项尾押题卷名/占位图残片", "A", 2, "auto", t19_opt_juan, "§214.61 押题卷页眉串末选项"),
    ("T22", "题干/选项方程组花括号拍平乱码", "A", 1, "out", t22_body_mojibake, "§214.61 OMML 花括号拍平不可重建"),
    ("T23", "解析花括号拍平乱码", "A", 2, "flag", t23_anl_mojibake, "§214.61 解析塌陷另案"),
    ("T20", "旧版 FIG 图标签残留", "A", 1, "auto", t20_fig_label, "§FIG 1,222 图在盘上但不渲染"),

    ("S01", "题干空或过短", "B", 1, "out", s01_empty_stem, "§小学空题干 130"),
    ("S02", "题干只剩图标记", "B", 1, "out", s02_only_img, "§401 只剩图标记"),
    ("S03", "选择题无选项", "B", 1, "out", s03_choice_no_opt, "§396 选项丢失"),
    ("S04", "填空题带 4 选项", "B", 2, "type", s04_fill_has_opt, "§15,702 qtype 误标"),
    ("S05", "同卷题干完全重复", "B", 1, "out", s05_dup_stem, "§34,070 卷内重复组"),
    ("S06", "同卷长答案塌缩", "B", 1, "out", s06_ans_collapse, "§167 A 类 551 卷"),
    ("S07", "无答案且无解析", "B", 1, "flag", s07_no_ans_no_anl, "§无答案题"),
    ("S08", "选择题仅 1 选项", "B", 1, "out", s08_opt_lt2, "§选项丢失"),
    ("S09", "qtype 非法值", "B", 1, "type", s09_bad_qtype, "§qtype 误标"),
    ("S10", "题干混入解题过程", "B", 1, "auto", s10_stem_has_solution, "§解析混为题干 3+309"),

    ("M01", "配图文件缺失", "C", 1, "flag", m01_img_missing, "§图片丢失 5,077"),
    (("M02", "配图破图（≤8px）", "C", 1, "out", m02_img_small, "§图太小 3 / 破图族")),
    ("M03", "配图过大", "C", 2, "flag", m03_img_big, "§图片太大 661 档"),
    ("M04", "选项图堆题干", "C", 1, "flag", m04_img_stack, "§166 44 题"),

    ("D01", "题干称如图但无图", "D", 2, "flag", d01_fig_nowhere, "§5,787 如图无图"),
    ("D02", "题干称有表但无表", "D", 2, "flag", d02_table_ref, "§1,095 表格拍平"),
]

by_code = {r[0]: r for r in RULES}

def judge_all(q, ctx=None):
    ctx = ctx or {}
    hits = []
    for code, name, group, sev, kind, fn, src in RULES:
        try:
            ok, det = fn(q, ctx)
        except Exception as e:
            ok, det = False, {"err": str(e)[:40]}
        if ok:
            hits.append((code, name, group, sev, kind, det, src))
    return hits

# ---------------------------------------------------------------- 字段级修复（auto 族）
# 放在这里而不是 qc_fix.py：入库闸门要在 ingest 里直接调用，不能 import 一个
# 带 argparse 的一次性脚本（那样会解析 sys.argv 并停在交互上）。

_SOLMARK = re.compile(r"\n\s*(【解析】|【详解】|【分析】|【点评】|解题思路|【思路点拨】|解[：:]|证明[：:])")
_SUBMAP = {chr(0x2080 + i): "^" + str(i) for i in range(10)}
_SUPMAP = {chr(0x2070 + i): str(i) for i in range(10)}
_SUPMAP.update({"⁻": "-", "⁺": "+"})

def _fix_T01(q, ctx):
    st = q.get("stem") or ""
    new = st
    for p in FOOT_PATTERNS:
        new = p.sub("", new)
    new = re.sub(r"\n{2,}", "\n", new).strip()
    return ("stem", new) if new != st and len(new) >= 8 else None

def _fix_T02(q, ctx):
    st = q.get("stem") or ""
    nm = (ctx.get("vname") or "").replace(" ", "")
    if len(nm) < 6:
        return None
    tail = st[-60:]
    idx = tail.find(nm[-12:]) if len(nm) >= 12 else tail.find(nm)
    if idx < 0:
        return None
    cut = len(st) - 60 + idx
    while cut > 0 and st[cut - 1] in " \n．.、（）()":
        cut -= 1
    new = st[:cut].strip()
    return ("stem", new) if len(new) >= max(8, len(st) * 0.5) else None

def _fix_T03(q, ctx):
    # 按顺序剥离首个含水印字段；空答案/空选项不清空，交回 HOLD 流程
    for f in ("stem", "analysis", "answer"):
        v = q.get(f) or ""
        if WM_RE.search(v):
            new = _wm_strip_text(v)
            new = re.sub(r"\n{2,}", "\n", new).strip()
            if new == v:
                continue
            if f == "stem" and len(IMG_RE.sub("", new).strip()) < 8:
                return None
            if f in ("analysis", "answer") and not new.strip():
                continue
            return (f, new)
    opts = _opts(q)
    if opts and any(WM_RE.search(str(o or "")) for o in opts):
        new = [_wm_strip_text(str(o or "")) for o in opts]
        if new != [str(o or "") for o in opts]:
            return ("options", json.dumps(new, ensure_ascii=False))
    return None

def _fix_T04(q, ctx):
    st = q.get("stem") or ""
    new = SECT_TAIL_RE.sub("", st).strip()
    return ("stem", new) if new != st and len(new) >= 8 else None

def _fix_T05(q, ctx):
    st = q.get("stem") or ""
    m = LEAK_RE.search(st)
    if not m or m.start() < 10:
        return None
    new = st[:m.start()].strip()
    return ("stem", new) if len(new) >= max(10, len(st) * 0.3) else None

def _fix_T07(q, ctx):
    an = q.get("analysis") or ""
    for m in NEXTQ_RE.finditer(an):
        if m.start() >= 30:
            new = an[:m.start()].strip()
            if len(new) >= 30:
                return ("analysis", new)
    return None

def _fix_T08(q, ctx):
    return ("answer", "") if len((q.get("answer") or "").strip()) >= 8 else None

def _fix_T09(q, ctx):
    a = q.get("answer") or ""
    new = re.sub(r"\s*第[一二三四五六七八九十]+[、章节][^\n]{0,20}$", "", a).strip()
    new = re.sub(r"\s*\n[一二三四五六七八九十]+、[^\n]{0,20}$", "", new).strip()
    return ("answer", new) if new != a else None

def _fix_T11(q, ctx):
    st = q.get("stem") or ""
    m = IMGBAD_RE.search(st)
    if not m:
        return None
    i = m.start() + len("【IMG:")
    j = st.find("\n", i)
    seg = st[i: j if j > 0 else len(st)].strip()
    if not seg or " " in seg:
        return None
    return ("stem", st[:i] + seg + "】" + st[i + len(seg):])

def _fix_T12(q, ctx):
    st = q.get("stem") or ""
    new = SLASH_RE.sub("", st)
    return ("stem", new) if new != st else None

def _fix_T13(q, ctx):
    st = q.get("stem") or ""
    new = CEDILLA_RE.sub("", st)
    return ("stem", new) if new != st else None

def _fix_T14(q, ctx):
    st = q.get("stem") or ""
    new = st.translate(str.maketrans(_SUBMAP))
    return ("stem", new) if new != st else None

def _fix_T15(q, ctx):
    st = q.get("stem") or ""
    def rep(m):
        e = m.group(1).lstrip("^")
        return "×10" + "".join(_SUPMAP.get(c, c) for c in e)
    new = SCI_RE.sub(rep, st)
    return ("stem", new) if new != st else None

def _fix_T17(q, ctx):
    o = _opts(q)
    new = [OPT_PREFIX_RE.sub("", x or "") for x in o]
    if new != o:
        return ("options", json.dumps(new, ensure_ascii=False))
    return None

def _fix_T19(q, ctx):
    opts = _opts(q)
    if not opts:
        return None
    new = []
    changed = False
    for i, o in enumerate(opts):
        s = str(o or "")
        stripped = _t19_strip(s, opts, i)
        if stripped is not None and stripped != s:
            new.append(stripped); changed = True
        else:
            new.append(s)
    return ("options", json.dumps(new, ensure_ascii=False)) if changed else None

def _fix_S10(q, ctx):
    st = q.get("stem") or ""
    if len(st) <= 180:
        return None
    m = _SOLMARK.search(st)
    if not m or m.start() < 20:
        return None
    new = st[:m.start()].strip()
    return ("stem", new) if len(new) >= 20 else None

def _fix_T20(q, ctx):
    for f in ("stem", "options", "answer", "analysis"):
        v = q.get(f) or ""
        if "【FIG:" in v:
            return (f, v.replace("【FIG:", "【IMG:"))
    return None

FIXERS = {"T01": _fix_T01, "T02": _fix_T02, "T03": _fix_T03, "T04": _fix_T04, "T05": _fix_T05,
          "T07": _fix_T07, "T08": _fix_T08, "T09": _fix_T09, "T11": _fix_T11, "T12": _fix_T12,
          "T13": _fix_T13, "T14": _fix_T14, "T15": _fix_T15, "T17": _fix_T17, "T19": _fix_T19, "S10": _fix_S10,
          "T20": _fix_T20}

def fix_field(code, q, ctx=None):
    """返回 (字段, 新值) 或 None；改完必须仍满足原规则不再命中（调用方复检）"""
    ctx = ctx or {}
    fn = FIXERS.get(code)
    return fn(q, ctx) if fn else None

if __name__ == "__main__":
    print("规则数", len(RULES))
    for code, name, group, sev, kind, fn, src in RULES:
        print("%-4s %-1s sev%d %-5s %-16s %s" % (code, group, sev, kind, name, src))
