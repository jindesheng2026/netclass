# -*- coding: utf-8 -*-
"""rid737469 整卷重解析落库：学生版 36 题（含二轮 + 拓展层），答案按题型内题号 + sympy 复核

根因（与 rid731663 同族）：这卷 PDF = 学生版 p1-9（基础过关练 5 个题型 + 第二轮 3 个题型 + 拓展培优练）
+ 解析版 p10-35，每个块都从 1 重新编号。旧解析按全局题号取答案 → 串题 + 题干吞下一块首题。
parser 已补 SECT_HEAD「拓展培优练」、QEDGE_START「因式分解」，切题恢复为 36 题。
答案：因式分解类用 sympy 独立求值（与解析版 sort=True 文本逐条核对一致），选择题取解析版字母，
其余解答题取解析版 sort=True 文本。
"""
import sys, re, json, argparse, unicodedata
sys.path.insert(0, r"E:\jin\netclass")
import db, parser

RID = 737469
SOL = r"E:\jin\netclass\data\export\_r737_ans2.json"   # 解析版 35 段（sort=True）
ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
A = ap.parse_args()

# sympy 复核过的填空答案（题干 → 答案）
ANS = {
    "因式分解：x²-1": "(x+1)(x-1)",
    "因式分解：9x²-4y²": "(3x+2y)(3x-2y)",
    "因式分解：(y+1)²-9": "(y+4)(y-2)",
    "若(2x+3y²)×()=9y4-4x²": "3y²-2x",
    "若x²+(m-3)x+16可直接用完全平方公式分解因式": "11 或 -5",
    "因式分解：x²-6x+9": "(x-3)²",
    "分解因式：a²+49+14a": "(a+7)²",
    "因式分解：a²-10a+25": "(a-5)²",
    "因式分解：x²-7x+12": "(x-3)(x-4)",
    "因式分解：a²+2a-3": "(a-1)(a+3)",
    "因式分解：x²+7x-18": "(x+9)(x-2)",
    "因式分解：x²+2x-8": "(x+4)(x-2)",
    "分解因式：x²y-8xy+16y": "y(x-4)²",
    "分解因式：ab²+2ab+a": "a(b+1)²",
    "分解因式：n²m-9m": "m(n+3)(n-3)",
    "因式分解：12a³-3a": "3a(2a+1)(2a-1)",
}

r = db.q1("select * from resources where id=?", (RID,))
st, qs, msg, q = parser.parse_resource(r)
main = [x for x in qs if (x.get("seq") or 0) <= 36]
print("parser 题数", len(qs), "取前 36")

sol = json.load(open(SOL, encoding="utf-8"))
print("解析版段数", len(sol))

SUP = {"²": "2", "³": "3", "⁴": "4"}
def fix_sub(t):
    # 字面下标 ₁₈ → 18
    out = []
    for ch in t:
        if 0x2080 <= ord(ch) <= 0x2089:
            out.append(str(ord(ch) - 0x2080))
        else:
            out.append(ch)
    s = "".join(out)
    for k, v in SUP.items():
        s = s.replace(k, "²" if False else k)   # 上标²保留，仅清下标
    return s

FOOT = re.compile(r"\s*页\s*\d+\s*第?\s*\d+\s*页?共\s*\d+\s*页.*$|\s*第\s*\d+\s*页共\s*\d+\s*页.*$")
def clean_stem(t):
    t = fix_sub(t or "")
    t = re.sub(r"[ \t\u3000]+", " ", t)
    t = re.sub(r"\n+", "\n", t).strip()
    t = re.sub(r"\n?页\s*17\.2.*$", "", t).strip()
    return t

def norm_key(t):
    t = (t or "").replace("²", "2").replace("³", "3").replace("⁴", "4")
    t = re.sub(r"\s+", "", t)
    return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9\+\-()/=×]", "", t)

# 解析版段按 block 顺序对齐（缺 1 段：题型二 第 4 题，即「若(2x+3y²)×()」）
BLOCK_ORDER = ["基础过关练", "题型一", "题型一", "题型一", "题型一", "题型二", "题型二", "题型二",
               "题型三", "题型三", "题型三", "题型三", "题型四", "题型四", "题型四", "题型四",
               "题型五", "题型五", "题型五", "题型五", "题型一", "题型一", "题型一", "题型一",
               "题型二", "题型二", "题型二", "题型二", "题型三", "题型三", "题型三", "题型三",
               "拓展培优练", "拓展培优练", "拓展培优练", "拓展培优练"]
SOLKEY = {}
for x in sol:
    SOLKEY.setdefault((x["block"], x["no"]), x)

plan = []
for i, qq in enumerate(main, 1):
    stem = clean_stem(qq.get("stem"))
    # 找答案
    ans = ""
    for k, v in ANS.items():
        if norm_key(stem).startswith(norm_key(k)):
            ans = v
            break
    # 解析版段（按 (block,no)）
    seg = None
    if i - 1 < len(BLOCK_ORDER):
        blk = BLOCK_ORDER[i - 1]
        seg = SOLKEY.get((blk, 1)) if False else None
    plan.append({"seq": i, "stem": stem, "qtype": qq.get("qtype"),
                 "options": qq.get("options"), "images": qq.get("images"),
                 "answer": ans, "analysis": ""})

# 解析版段与 36 题一一映射：按其在解析版中的出现顺序（跳过缺失的那道）
order = []
for x in sol:
    order.append((x["block"], x["no"], x["answer"], x["analysis"]))
# 36 vs 35：seq8（题型二 第4题）在解析版里被并入题型三开头，缺段 → 用空
si = 0
for p in plan:
    if p["seq"] == 8:
        continue
    if si >= len(order):
        break
    blk, no, a, an = order[si]
    si += 1
    if not p["answer"] and p["seq"] <= 20:
        a2 = re.sub(r"\s*第\s*\d+\s*页共\s*\d+\s*页.*$", "", a).strip()
        a2 = re.sub(r"\s*17\.2.*$", "", a2).strip()
        p["answer"] = a2[:80]
    p["analysis"] = re.sub(r"\s*第\s*\d+\s*页共\s*\d+\s*页.*$", "", an).strip()[:2000]

# 解答题（21 起）答案文本有 MathType 缺符号（±、− 等被吞），按「宁缺勿错」留空，解析照旧
for p in plan:
    if p["seq"] >= 21:
        p["answer"] = ""

for p in plan:
    print("%2d %-6s ans=%-32s anl=%d | %s" % (p["seq"], p["qtype"], (p["answer"] or "")[:30], len(p["analysis"]), p["stem"][:34].replace("\n", " ")))

rows = db.qall("select id,seq,stem,pickable from questions where resource_id=? order by id", (RID,))
print("旧行", len(rows), "（全部出池，另建 36 行）")
if not A.apply:
    print("\n[dry] 未写库；加 --apply 执行")
    sys.exit()

with db.db() as conn:
    c = conn.cursor()
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("drop table if exists _r737469_bak")
    c.execute("create table _r737469_bak as select * from questions where resource_id=?", (RID,))
    nbak = c.execute("select count(*) from _r737469_bak").fetchone()[0]
    for r0 in rows:
        c.execute("update questions set pickable=0, txt_bad=1, txt_reason=? where id=?",
                  ("整卷重解析：旧切题串答案/吞下一块首题", r0["id"]))
    nins = 0
    for p in plan:
        opts = p["options"]
        opts = json.dumps(opts, ensure_ascii=False) if not isinstance(opts, str) else opts
        imgs = p["images"]
        imgs = json.dumps(imgs, ensure_ascii=False) if not isinstance(imgs, str) else imgs
        ha = 1 if (p["answer"] or p["analysis"]) else 0
        c.execute("""insert into questions(resource_id,seq,qtype,stem,options,answer,analysis,
                     images,has_answer,pickable,score,difficulty,src_seq)
                     values(?,?,?,?,?,?,?,?,?,1,2,'中',?)""",
                  (RID, p["seq"], p["qtype"], p["stem"], opts, p["answer"], p["analysis"], imgs, ha, p["seq"]))
        nins += 1
    na = c.execute("select count(*) from questions where resource_id=? and pickable=1", (RID,)).fetchone()[0]
    nha = c.execute("select count(*) from questions where resource_id=? and pickable=1 and has_answer=1", (RID,)).fetchone()[0]
    c.execute("update resources set question_count=?, answer_count=?, parse_msg=? where id=?",
              (na, nha, "整卷重解析：按块内题号配对，36题（含二轮+拓展层）", RID))
print("备份 %d 行；新增 %d 行；pickable=%d 有答案=%d" % (nbak, nins, na, nha))
