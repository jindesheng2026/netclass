# -*- coding: utf-8 -*-
"""D488 #2106345 广告/引流板块摘除：题干末段「通用解题思路」残文 + 二维码/logo 广告图；
解析内同一思路块 + 两张广告图。本题几何配图 p5_2/p18_1/p19_2 保留。
备份 _outside_fix_bak act=ad_block，q_review_log OUTFIX。--dry|--apply"""
import sqlite3, os, sys, re, time, io, json

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
QID = 2106345
AD_TOK = {"p739828_p6_4.png", "p739828_p6_3.png", "p739828_p19_4.png", "p739828_p19_3.png"}
KEEP_TOK = {"p739828_p5_2.png", "p739828_p18_1.png", "p739828_p19_2.png"}
IMG = re.compile(r"【IMG:([^】]+)】")
THINK = "模型背后的通用解题思路"

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.row_factory = sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")

d = con.execute("SELECT * FROM questions WHERE id=?", (QID,)).fetchone()
if not d:
    print("不存在"); con.close(); sys.exit(1)
stem, ana = d["stem"] or "", d["analysis"] or ""

# 题干：思路段起至末尾整段删
new_stem = re.sub(r"\n?" + re.escape(THINK) + r".*$", "", stem, flags=re.S).rstrip()
# 解析：思路块（思路行 + 紧随两张广告图）整块删
blk = (r"\n?" + re.escape(THINK) +
       r"：①从问题出发开始思考；②遇到困难回头看条件；③注意每一小问之间的联系"
       r"\n【IMG:p739828_p19_4\.png】 【IMG:p739828_p19_3\.png】")
new_ana, n = re.subn(blk, "", ana, flags=re.S)
new_ana = new_ana.rstrip()

# 护栏
def alnum(t): return re.sub(r"\s", "", t)
stem_toks = {m.group(1) for m in IMG.finditer(new_stem)}
ana_toks = {m.group(1) for m in IMG.finditer(new_ana)}
errs = []
if AD_TOK & (stem_toks | ana_toks): errs.append("广告图残留")
if not (KEEP_TOK & stem_toks): errs.append("题干几何图丢失")
if not (KEEP_TOK & ana_toks): errs.append("解析配图丢失")
if len(alnum(re.sub(r"【IMG:[^】]+】", "", new_stem))) < 12: errs.append("题干正文过短")
if "求证" not in new_stem or "BE" not in new_stem: errs.append("题干三问残缺")
if "BE⊥AD" not in new_ana: errs.append("解析结论丢失")
if n != 1: errs.append(f"解析思路块命中 {n} 次")

print("题干新:", new_stem)
print("\n解析新:", new_ana)
print("\n题干图", stem_toks, "解析图", ana_toks)
print("护栏问题:", errs or "无")

if errs:
    print("中止：护栏不符，未写库"); con.close(); sys.exit(1)
if not APPLY:
    print("\nDRY（未写库）"); con.close(); sys.exit(0)

now = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
             (QID, d["resource_id"], "ad_block", "stem", stem, now))
con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
             (QID, d["resource_id"], "ad_block", "analysis", ana, now))
con.execute("UPDATE questions SET stem=?, analysis=? WHERE id=?", (new_stem, new_ana, QID))
con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
               VALUES(?,?,?,?,?,?,?)""",
            (QID, d["resource_id"], "OUTFIX", "d488_ad_block",
             "摘除题干/解析通用思路残文与人像二维码、广告 logo", 2, now))
con.commit()
# 复核残留
chk = con.execute("SELECT stem,analysis FROM questions WHERE id=?", (QID,)).fetchone()
left = {m.group(1) for m in IMG.finditer(chk["stem"]) } | {m.group(1) for m in IMG.finditer(chk["analysis"])}
print("已写库；广告图残留:", AD_TOK & left or "无")
con.close()
