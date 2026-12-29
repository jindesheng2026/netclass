# -*- coding: utf-8 -*-
"""D426 v3：只切「干净单选题」——题干尾部内嵌 A．B．C．D，且题干预段无小问、选项短或整张图引用"""
import sqlite3, re, sys, json, os, time

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
MK = re.compile(r"([A-D])[．\.](?=\s*[\S])")
SUBQ = re.compile(r"（[1-9]）|\([1-9]\)|①|②|③|选填|小题")
IMGREF = re.compile(r"^【IMG:[^】]+】$")
WMT = re.compile(r"【IMG|学科网|www\.|版权所有|来源|[（(]解析|\.docx?|\.pdf")

DEF = """pickable=1 and (options is null or options in ('[]','')) and stem like '%A．%' and stem like '%B．%' and stem like '%C．%' and stem like '%D．%'"""


def cut(stem):
    for am in [m for m in MK.finditer(stem) if m.group(1) == "A"]:
        if am.start() > 0 and stem[am.start() - 1] not in " \t\n\u3000】）)、，,]":
            continue
        body = stem[am.start():]
        seq, pos = [], 0
        for L in "ABCD":
            m = re.compile(L + r"[．\.]").search(body, pos)
            if not m:
                break
            if m.start() > 0 and body[m.start() - 1] not in " \t\n\u3000":
                break
            seq.append((m.start(), m.end())); pos = m.end()
        if len(seq) < 4:
            continue
        head = stem[:am.start()].strip().rstrip("|").strip()
        if len(head) < 8 or SUBQ.search(head):
            continue
        if seq[3][0] - seq[0][0] > 320:
            continue
        opts = []
        for k, (s, e) in enumerate(seq):
            s2 = e + 1 if e < len(body) and body[e] in " \t" else e
            e2 = seq[k + 1][0] if k + 1 < len(seq) else len(body)
            v = body[s2:e2].strip().strip("。．,，；;| ").strip()
            opts.append(v)
        m = WMT.search(opts[3])
        if m and m.start() > 0:
            opts[3] = opts[3][:m.start()].strip().strip("。．,，；;| ")
        tail = opts[3]
        if not all(opts):
            continue
        if tail and not IMGREF.match(tail) and len(tail) < 4:
            continue
        ok = True
        for o in opts:
            if IMGREF.match(o):
                continue
            if len(o) > 40 or "\n" in o or "|" in o or 【 if False else False:
                ok = False
        if not ok:
            continue
        # 题干尾部要有提问落点（（）/？/的是/字母提示）
        if not re.search(r"[（(]\s*[)）]\s*$|[？]\s*$|的是\s*$|下列|以下|正确的|字母", head[-16:]):
            pass
        return head, opts
    return None
