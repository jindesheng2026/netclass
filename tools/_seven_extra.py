# -*- coding: utf-8 -*-
"""七科补扫两条：乱码、残留网址/机构串"""
import sqlite3, json, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
SUBJ = ["英语","语文","生物","历史","地理","道法","科学"]
URL = re.compile(r'https?://|www\.[a-z0-9\-]+\.|\.com/|\.cn/|jyresource|speiyou', re.I)
def bad_chars(t):
    # 拉丁补充区/组合符号/私用区/替换符：正常中文题面不该成片出现
    n = 0
    for ch in t:
        o = ord(ch)
        if 0x00A0 <= o <= 0x024F or 0xE000 <= o <= 0xF8FF or o == 0xFFFD:
            n += 1
    return n
for subj in SUBJ:
    c = collections.Counter(); n = 0
    for r in con.execute("""select q.id,q.stem,q.options from questions q join resources r on q.resource_id=r.id
                            where r.subject=?""", (subj,)):
        n += 1
        s = (r["stem"] or "") + " " + (r["options"] or "")
        if URL.search(s): c["网址/机构串"] += 1
        if bad_chars(r["stem"] or "") >= 3: c["题干乱码"] += 1
    print("%-4s %6d  %s" % (subj, n, dict(c)))
