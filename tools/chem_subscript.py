# -*- coding: utf-8 -*-
"""化学式数字下标归位：Na2CO3 → Na₂CO₃、Ca(OH)2 → Ca(OH)₂、2Ca2+ → 2Ca²⁺。

背景：doc/pdf 转文本后，原子个数下标全部退化成平排数字，化学语义失真
（O2- 与 O²⁻、2Ca2+ 与 2Ca²⁺）。此前 textkit._rows_subsup 只能救排版上
仍保留下标字号的文件，.doc/.pdf 平面文本救不回来，故做字符级推断。

只改 stem/options/answer/analysis 中的化学式片段，不动结构字段。
用法：
  python tools/chem_subscript.py dry 25      # 抽样看 diff
  python tools/chem_subscript.py run         # 全量写入
  python tools/chem_subscript.py one <qid>   # 单题试算
"""
import sqlite3, re, sys, os, json, datetime

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")

# 真实元素符号（1–118），用于排除 A2 / B2 / V1 这类编号
ELEMS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn
Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu
Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ac Th Pa U Np Pu Am Cm
Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og""".split())
E = "|".join(sorted(ELEMS, key=len, reverse=True))     # 长的优先，避免 V/Va
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")

# 一个化学式 token：元素(数字|括号组)*，可带电荷后缀
# 例：Na2CO3 / Ca(OH)2 / Fe2(SO4)3 / CuSO4·5H2O / SO4^2- / O2-
TOKEN = re.compile(
    r"(?<![A-Za-z0-9₀-₉])"                      # 左边界
    r"((?:%s)(?:\d|\((?:%s)(?:\d)*(?:%s)(?:\d)*\)\d*)*(?:\d)*(?:\^?\d*[+-])?)"
    r"(?:·\d*(?:%s)(?:\d)*(?:%s)(?:\d)*)*"      # 结晶水
    % (E, E, E, E, E)
)
# 更实用的做法：先抠出「疑似化学式」连续片段，再逐段判定
FRAG = re.compile(r"[A-Za-z0-9()\[\]·^+\-]+")


ION = re.compile(r"(?:%s)\d[+\-]" % E)          # 单原子离子：Al3+ / Ca2+ / Cl-
COEF = re.compile(r"^\d+(?=[A-Z])")             # 计量系数：2H2O 的 2
# 只有这些元素允许「单字母+数字」直接成分子式（O2/N2/H2/Cl2/S8/P4…），
# 避免把 V1 / B2 / W3 这类编号改坏
DIATOMIC = set("H O N F Cl Br I S P C".split())
# 金属（阳离子）+ 非金属（阴离子）分开：正号只对金属/H 成立，负号只对非金属成立
METALS = set("""Li Na K Rb Cs Be Mg Ca Sr Ba Al Ga In Tl Fe Co Ni Cu Zn Ag Cd Sn Pb Bi Mn Cr""".split())
NONMETALS = set("H B C N O F Si P S Cl Se Br I Te".split())


def ion_or_atoms(s, coef=""):
    """单元素 + 数字 + 电荷：数字是电荷数还是原子数。"""
    mi = re.fullmatch(r"((?:%s))(\d)([+\-])" % E, s)
    if not mi:
        return None
    el, d, sg = mi.group(1), int(mi.group(2)), mi.group(3)
    charge = False
    if sg == "+" and el in METALS and d <= 3:          # Al3+ / Ca2+ / Fe3+
        charge = True
    elif sg == "-" and el in NONMETALS and d <= 2:     # O2- / S2-
        charge = True
    if charge:
        return coef + el + str(d).translate(SUP) + sg.translate(SUP)
    # 其余是聚合微粒：N5- → N₅⁻、I3- → I₃⁻；N2+ 里的 + 是方程式加号，整体交回上层
    if sg == "-" or el in METALS or d > 3:
        return coef + el + str(d).translate(SUB) + sg.translate(SUP)
    return None


def convert_formula(s):
    """尝试把 s 当成一个化学式做下标化；不是化学式则原样返回。"""
    if not s or len(s) > 40 or "(cid:" in s:
        return None
    # 幂等：已带 Unicode 下标的先还原成普通数字再统一输出，避免二次处理时错位
    s = s.translate(SUB2PLAIN)
    # 结晶水：CuSO4·5H2O
    if "·" in s:
        parts = s.split("·")
        outs = []
        for p in parts:
            cv = convert_formula(p)
            if cv is None:
                return None
            outs.append(cv)
        return "·".join(outs)
    coef = ""
    m0 = COEF.match(s)
    if m0:
        coef, s = m0.group(0), s[m0.end():]
    # 单原子离子：数字 ≤3 且元素是金属或常见一价/二价非金属时，数字是电荷数
    # （Al3+ → Al³⁺，Ca2+ → Ca²⁺，O2- → O²⁻）；N5- / S8 这类多原子离子走下标
    r = ion_or_atoms(s, coef)
    if r:
        return r
    # 含氧酸根等：SO42- → SO₄²⁻（末位数字是电荷数，前一位是原子数）
    mc = re.fullmatch(r"((?:%s)(?:\d)*(?:%s)(?:\d)+)(\d)([+\-])" % (E, E), s)
    if mc:
        b = re.sub(r"(?<=[A-Za-z)₀-₉])(\d+)", lambda x: x.group(1).translate(SUB), mc.group(1))
        return coef + b + mc.group(2).translate(SUP) + mc.group(3).translate(SUP)
    # 单质：O2 / N2 / H2（仅白名单元素，且不带系数歧义）
    ms = re.fullmatch(r"((?:%s))(\d)" % E, s)
    if ms and ms.group(1) in DIATOMIC:
        return coef + ms.group(1) + ms.group(2).translate(SUB)
    # 其余「单元素+数字」（V1 / W3 / B2）判为编号，不改
    if re.fullmatch(r"(?:%s)\d+" % E, s):
        return None
    m = re.fullmatch(r"((?:%s)(?:\d)*(?:(?:\((?:(?:%s)(?:\d)*)+\)\d*)|(?:%s)(?:\d)*)*)"
                     r"((?:\^(?:\d*[+-])|(?:\d*[+-]))?)" % (E, E, E), s)
    if not m:
        return None
    body, tail = m.group(1), m.group(2) or ""
    if not re.search(r"\d", body + tail):
        return None
    # 至少两种不同元素（H2O / NaClO 的末位原子不带数字是正常的；
    # B2B 这类其实是编号，只有一种元素，排除）
    if len(set(re.findall(r"(?:%s)" % E, body))) < 2:
        return None
    # 至少两个元素，或单元素 + 数字（O2/H2/N2/Cl2 这类单质）
    if len(re.findall(r"(?:%s)" % E, body)) < 1:
        return None
    body = re.sub(r"(?<=[A-Za-z)₀-₉])(\d+)", lambda x: x.group(1).translate(SUB), body)
    if tail:
        body += tail.lstrip("^").translate(SUP)
    return coef + body


SUP2SUB = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "₀₁₂₃₄₅₆₇₈₉")
SUB2PLAIN = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
STRAY = re.compile(r"(?<=[A-Za-z0-9)])[)）]\s*([⁰¹²³⁴⁵⁶⁷⁸⁹])")   # Ca(HCO3)² 类
UNIT1 = re.compile(r"(mol|mL|kg|kJ|kPa|MPa|Pa|Hz|cm|L|g|m|s|J|K|W|V|A|N)[－\-−]1(?![0-9])")


def _sub_bracket(m):
    """括号内必须含元素符号才认定是化学式（（4）² 是题号，不动）。"""
    if not re.search(r"[A-Z]", m.group(1)):
        return m.group(0)
    return m.group(0)[:-1] + m.group(2).translate(SUP2SUB)


def fix_stray(text):
    """括号后压在上方的数字（Al(NO3)³）还原为下位数字；单位 mol－1 → mol⁻¹。"""
    if not text:
        return text
    t = re.sub(r"[（(]([^()（）]{0,20})[)）]\s*([⁰¹²³⁴⁵⁶⁷⁸⁹])", _sub_bracket, text)
    t = UNIT1.sub(lambda m: m.group(1) + "⁻¹", t)
    # 破折号当负号：只在后面紧跟括号/中文/标点时（O2—（3）），箭头 — 保留
    t = re.sub(r"(?<=[A-Za-z0-9\u2080-\u2089)])[—－−](?=[（(。，；、\u4e00-\u9fff])", "-", t)
    return t


def rewrite(text):
    text = fix_stray(text)
    if not text:
        return text, 0
    out = []
    n = 0
    for piece in re.split(r"([\u4e00-\u9fff，。、；：？！“”‘’（）【】\s])", text):
        if not piece or re.search(r"[\u4e00-\u9fff\s]", piece):
            out.append(piece); continue
        segs = re.findall(r"[A-Za-z0-9()\[\]·^+\-—－−₀-₉]+|[^A-Za-z0-9()\[\]·^+\-—－−₀-₉]+", piece)
        for i, seg in enumerate(segs):
            if not re.search(r"[A-Z]", seg):
                out.append(seg); continue
            nxt = segs[i + 1][:1] if i + 1 < len(segs) else ""
            ri = ion_or_atoms(seg)             # Al3+ / Ca2+ 是离子，不是方程式加号
            if ri:
                out.append(ri); n += 1; continue
            oper = seg.rstrip("+")            # 结尾 + 是方程式加号（CuSO4+ H2O）
            if seg.endswith("+") and (not nxt or nxt in " =→═+（("):
                nv, c = rewrite(oper)
                out.append(nv + "+"); n += c; continue
            cv = convert_formula(seg)
            if not cv and "+" in seg and not seg.endswith("+"):
                # 方程式连写：CaCO3+2HCl===CaCl2 按加号拆开逐段处理
                ps = seg.split("+")
                conv = [convert_formula(p) or p for p in ps]
                if any(c != p for c, p in zip(conv, ps)):
                    out.append("+".join(conv)); n += 1; continue
            if cv and cv != seg:
                out.append(cv); n += 1
            else:
                out.append(seg)
    return "".join(out), n


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
    lim = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 25
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    if mode == "one":
        q = c.execute("select id,stem,options,answer from questions where id=?", (int(sys.argv[2]),)).fetchone()
        for f in ("stem", "options", "answer"):
            print(f, "→", rewrite(q[f])[0][:300]); return
    rows = c.execute("""select q.id,q.stem,q.options,q.answer,q.analysis from questions q
        join resources r on r.id=q.resource_id where r.subject='化学'""").fetchall()
    hits = []
    tot_fix = 0
    for q in rows:
        ch = {}
        for f in ("stem", "options", "answer", "analysis"):
            nv, n = rewrite(q[f])
            if n:
                ch[f] = (q[f], nv, n); tot_fix += n
        if ch:
            hits.append((q["id"], ch))
    print("化学题 %d，需改 %d 题，共 %d 处" % (len(rows), len(hits), tot_fix))
    print("\n=== 抽样 diff（%d 条）===" % min(lim, len(hits)))
    for qid, ch in hits[:lim]:
        for f, (old, new, n) in ch.items():
            o = old if len(old) <= 200 else old[:200] + "…"
            v = new if len(new) <= 200 else new[:200] + "…"
            print("#%d [%s]\n  旧 %s\n  新 %s" % (qid, f, o.replace("\n", "⏎"), v.replace("\n", "⏎")))
    if mode != "run":
        print("\n[dry] 加 run 写入"); return
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log = []
    for qid, ch in hits:
        sets, args = [], []
        for f, (old, new, n) in ch.items():
            sets.append("%s=?" % f); args.append(new)
            log.append([qid, "化学式下标", (old or "")[:200], (new or "")[:200], n, ts])
        args.append(qid)
        c.execute("update questions set %s where id=?" % ",".join(sets), args)
    c.commit()
    with open(os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
        import csv; csv.writer(f).writerows(log)
    print("\n已写 %d 题 %d 处" % (len(hits), len(log)))


if __name__ == "__main__":
    main()
