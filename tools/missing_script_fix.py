# -*- coding: utf-8 -*-
"""missing_script 在池 18 条：把变量后的裸数字指数转上标
安全闸：
 1) 先遮罩 【IMG:...】 图片引用，绝不改动图片文件名
 2) 只改小写字母后的 1-2 位数字（跳过 S1/S2 这类下标标号、选项字母 A2）
 3) 数字后不得紧跟数字，也不得跟着中文量词（小时/分/元/米/克/人/个/次/天/页/条/度/升）
 4) 单题改动处数 1..12，且改后总长度不变
用法：python tools/missing_script_fix.py [--apply]
"""
import sqlite3, re, sys, datetime

DB = r"E:\jin\netclass\data\app.db"
APPLY = "--apply" in sys.argv
now = datetime.datetime.now().isoformat(timespec="seconds")
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
IMG = re.compile(r"【IMG:[^】]*】")
PAT = re.compile(r"(?<=[a-z])(\d{1,2})(?![0-9])(?![小时分元米克人个次天页条度升])")
UNIT = re.compile(r"(?:小时|分钟|元|米|克|厘米|千米|人|个|次|天|页|条|度|升|岁|本|支|辆)")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
rows = con.execute("""select f.qid,f.rid,q.stem from quality_flags f join questions q on q.id=f.qid
 where f.flag='missing_script' and f.active=1 and q.pickable=1""").fetchall()

def fix(s):
    spans = [m.span() for m in IMG.finditer(s or "")]
    def inside(i):
        return any(a <= i < b for a, b in spans)
    out = []
    cnt = 0
    pos = 0
    for m in PAT.finditer(s or ""):
        i = m.start()
        if inside(i):
            continue
        tail = s[i + len(m.group(1)): i + len(m.group(1)) + 3]
        if UNIT.match(tail):
            continue
        out.append(s[pos:i])
        out.append("".join(c.translate(SUP) for c in m.group(1)))
        pos = i + len(m.group(1))
        cnt += 1
    out.append(s[pos:])
    t = "".join(out)
    return (t, cnt) if 1 <= cnt <= 12 and len(t) == len(s or "") else (None, cnt)

ok = 0
for qid, rid, stem in rows:
    t, cnt = fix(stem or "")
    if t is None:
        print("SKIP", qid, "cnt", cnt, (stem or "")[:60].replace("\n", " "))
        continue
    ok += 1
    if not APPLY and ok <= 3:
        i = next((k for k in range(min(len(stem), len(t))) if stem[k] != t[k]), 0)
        print("SAMPLE", qid, "|旧:", stem[max(0, i - 20): i + 30].replace("\n", " "))
        print("        |新:", t[max(0, i - 20): i + 30].replace("\n", " "))
    if APPLY:
        con.execute("insert into _warn_bak (qid,field,old_len,old,at) values (?,?,?,?,?)",
                    (qid, "stem", len(stem or ""), stem, now))
        con.execute("update questions set stem=? where id=?", (t, qid))
        con.execute("update quality_flags set active=0 where qid=? and flag='missing_script'", (qid,))

print("可修", ok, "/", len(rows), "APPLY" if APPLY else "DRY")
if APPLY:
    con.commit()
    q = lambda s: con.execute(s).fetchone()[0]
    print("在池", q("select sum(pickable) from questions"),
          "| 在池带flag", q("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""),
          "| sev1", q("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and f.sev=1 and q.pickable=1"""))
con.close()