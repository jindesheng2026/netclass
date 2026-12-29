# -*- coding: utf-8 -*-
"""D505 十条报单同族扫描（只读 dry，单进程权威计数）。
A1 联立缺行 / A2 关系式丢失（条件残缺）；B 变量塌陷；C 表格塌行（呈现）；
D 解析炸行（呈现）；E 尾部大题行/题型标题混入；F 选项项内混图/解析多余残图；
G 小图低分辨率（查 media 实际尺寸）。
回归：2211299=A1, 2110720=B, 1855584=C, 2142533=D, 2150918=E,
      1865116=A2+E, 2132365=F, 1852539=G, 1838180=B, 1649577=G。"""
import sqlite3, csv, os, re, json, collections, datetime
from PIL import Image

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
MEDIA = os.path.join(ROOT, "data", "media"); EXP = os.path.join(ROOT, "data", "export")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
sm = {r[0]: r[1] or "" for r in con.execute("SELECT id,subject FROM resources")}

IMG_RE = re.compile(r"【IMG:([^】\n]*)】")
LABEL = re.compile(r"[①②③④⑤]")
OP = re.compile(r"[+\-−×÷=／/]")
GREEK = re.compile(r"[αβγδεζηθικλμνξοπρστυφχψωℎ𝑡𝑎𝑏𝑐𝑥𝑦𝑧𝑚𝑛]")
LAT = re.compile(r"[a-zA-Z]")
FRAG = re.compile(r"^\s*[0-9\s\-−.,×÷+]{1,8}\s*$")
E_BIGHEAD = re.compile(r"^\s*[一二三四五六七八九十]+、\s*[^\n]{0,18}(填空|计算|解答|选择|实验|探究|应用|连线|综合|作图|专题|证明|应用题)")
E_SCORE = re.compile(r"[（(]\s*本题满分\s*\d+\s*分\s*[）)]")
E_TTYPE = re.compile(r"【\s*题型\s*\d*\s*】|【\s*考点[^】]*】|【\s*知识点[^】]*】")
# 答案得分点行：（1）…（1分）/ ①…分，排除
E_ANSPT = re.compile(r"^[（(]\s*\d+\s*[）).、]")
A2_HOLE = re.compile(r"(设|则|已知|若|对于|方程|函数|式|关系式|表达式)\s{1,3}(是|的|为|有|与|随)")
C_WORD = re.compile(r"(下表|表格|如表|统计表|调查结果|统计图|数据如下|如下表|上表)")
B_VAR_CTX = re.compile(r"(方程|代数式|单项式|同类项|等式|函数|方程组|比值|分式|根式|不等式|系数|变量|倒数|相反数|平方根|因式)")
B_PURECALC = re.compile(r"^\s*(计算|化简|因式分解|分解因式|求下列各数的倒数|求值|口算|脱式计算|竖式计算|简便计算|求下列)")
OPT_LET = re.compile(r"^[A-D]$")

def strip_img(s): return IMG_RE.sub(" ", s or "")

def A1(stem):
    s = strip_img(stem)
    if "方程组" not in s: return None
    lines = [l.strip() for l in s.split("\n") if l.strip()]
    eq = [l for l in lines if "=" in l]
    lab = LABEL.findall(s)
    if len(eq) == 1 and len(lab) >= 1:
        # 一行内分号/逗号并列两个等式 = 完整联立，不误判
        if eq[0].count("=") >= 2 or ";" in eq[0] or "；" in eq[0]:
            return None
        return f"A1 方程组仅 {len(eq)} 行方程，标号 {''.join(lab)}（缺另一方程）"
    return None

def A2(stem):
    s = strip_img(stem)
    if A2_HOLE.search(s) and "=" not in re.sub(r"【题型[^】]*】|【考点[^】]*】", "", s):
        return "A2 关系式/条件句虚词洞（公式矢量层未抽出）"
    return None

def B(stem):
    s = strip_img(stem)
    flat = re.sub(r"\s", "", s)
    if len(flat) < 12 or not B_VAR_CTX.search(s): return None
    if B_PURECALC.match(s): return None  # 纯数字计算题，无字母是正常
    letters = len(LAT.findall(s)) + len(GREEK.findall(s))
    ops = len(OP.findall(s)); zh = len(re.findall(r"[一-鿿]", s))
    if letters <= 1 and ops >= 2 and zh < 12:
        frag = sum(1 for l in s.split("\n") if FRAG.match(l))
        if frag < 3:
            return f"B 变量字母 {letters}、运算符 {ops}、中文 {zh}（变量塌陷/符号碎片）"
    return None

def C(stem):
    s = strip_img(stem)
    if C_WORD.search(s) and "<table" not in s and "|" not in s:
        if len(re.findall(r"\d+", s)) >= 3:
            return "C 表格数据平铺未转结构（呈现类）"
    return None

def D(analysis):
    al = analysis or ""
    if not al.strip(): return None
    frag = [l.strip() for l in al.split("\n") if FRAG.match(l)]
    if len(frag) >= 2:
        return f"D 解析 {len(frag)} 行纯数字碎片（分数/上标炸行）"
    return None

def E(stem, analysis):
    hits = []
    for src, txt in (("stem", stem or ""), ("analysis", analysis or "")):
        lines = [l.strip() for l in txt.split("\n") if l.strip()]
        if not lines: continue
        last = lines[-1]  # 只认尾行混入
        if E_ANSPT.match(last): continue
        if E_BIGHEAD.match(last) or E_SCORE.search(last):
            hits.append(f"{src}尾大题行:{last[:16]}")
        elif E_TTYPE.search(last) and len(last) <= 24:
            hits.append(f"{src}尾标题:{last[:16]}")
    return ("E " + "；".join(hits[:2])) if hits else None

def F(stem, options, analysis):
    hits = []
    try: opts = json.loads(options or "[]")
    except Exception: opts = []
    if isinstance(opts, list):
        for i, o in enumerate(opts):
            if not isinstance(o, str): continue
            imgs = IMG_RE.findall(o)
            if not imgs: continue
            # 纯图选项（整项仅 IMG 标记）合法；文字项粘残图才是混入
            text = IMG_RE.sub("", o).strip()
            if text:
                hits.append(f"opt{i+1}文字项粘图")
    return ("F " + "；".join(hits[:2])) if hits else None

def G(rid, images):
    try: imgs = json.loads(images or "[]")
    except Exception: return None
    small = []
    for fn in imgs:
        p = os.path.join(MEDIA, str(rid), fn)
        if not os.path.exists(p): continue
        try:
            im = Image.open(p); w, h = im.size; sz = os.path.getsize(p)
            if w < 200 or h < 100 or w * h < 15000 or sz < 5000:
                small.append(f"{fn}({w}×{h},{sz//1024}KB)")
        except Exception: pass
    return ("G 小图 " + "、".join(small[:2])) if small else None

rows = con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,pickable FROM questions").fetchall()
out = []; stat = collections.Counter(); pool = collections.Counter(); subj = collections.Counter()
for d in rows:
    qid, rid, seq, qt, st, op, an, al, im, pk = d
    sub = sm.get(rid, "")
    if sub not in ("数学", "物理", "化学", "科学"): continue
    tags = [t for t in (A1(st), A2(st), B(st), C(st), D(al), E(st, al), F(st, op, al)) if t]
    # G 小图需逐张核 media 尺寸，单独脚本 d505_g_smallimg.py 处理
    if not tags: continue
    bucket = ";".join(t.split(" ")[0] for t in tags)
    out.append({"qid": qid, "rid": rid, "pool": pk, "subject": sub, "qtype": qt, "seq": seq,
                "bucket": bucket, "reason": " || ".join(tags),
                "stem": (st or "")[:300], "options": (op or "")[:120],
                "answer": (an or "")[:80], "analysis": (al or "")[:120]})
    stat[bucket] += 1; pool[bucket] += 1 if pk == 1 else 0; subj[sub] += 1

print("候选", len(out), "在池", sum(1 for r in out if r["pool"] == 1))
for k, v in stat.most_common(15): print("  ", k, v, "在池", pool[k])
print("学科", dict(subj.most_common()))
reg = {2211299: "A1", 2110720: "B", 1855584: "C", 2142533: "D", 2150918: "E",
       1865116: "A2", 2132365: "F", 1852539: "G", 1838180: "B", 1649577: "G"}
byid = {r["qid"]: r["bucket"] for r in out}
for q, ex in reg.items():
    print(f"  回归 {q}: {byid.get(q,'未命中')}  期望 {ex}")
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
fp = os.path.join(EXP, f"d505_eqvar_{stamp}.csv")
with open(fp, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print("台账", fp)
con.close()
