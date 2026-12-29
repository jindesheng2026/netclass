# -*- coding: utf-8 -*-
import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
MAP = {
 "\uf020":" ","\uf02b":"+","\uf02d":"-","\uf03d":"=","\uf03c":"<","\uf03e":">",
 "\uf028":"(","\uf029":")","\uf05b":"[","\uf05d":"]","\uf07b":"{","\uf07d":"}",
 "\uf02c":",","\uf02e":".","\uf02f":"/","\uf070":"π","\uf04c":"⋯",
 "\uf0b4":"×","\uf0b8":"÷","\uf0b1":"±","\uf0a3":"≤","\uf0b3":"≥","\uf0b9":"≠",
 "\uf0bb":"≈","\uf0a5":"∞","\uf0d6":"√","\ue003":" ","\uf056":"▱",
}
TR = str.maketrans(MAP)
rows = c.execute("select id,resource_id,stem,options,answer,analysis from questions where pickable=1").fetchall()
hit = []
for qid, rid, st, op, an, al in rows:
    blob = (st or "") + (op or "") + (an or "") + (al or "")
    if any(0xE000 <= ord(ch) <= 0xF8FF for ch in blob):
        hit.append((qid, rid, st, op, an, al))
print("命中", len(hit), "题")
for qid, rid, st, op, an, al in hit[:4]:
    print("\n== qid", qid, "rid", rid)
    print(" 旧:", repr((st or "")[:120]))
    print(" 新:", repr((st or "").translate(TR)[:120]))
