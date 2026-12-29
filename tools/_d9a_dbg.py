# -*- coding: utf-8 -*-
import os, re, sys, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import app as A

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
for rid, qid in ((44505, 60), (40350, 477), (44502, 502)):
    stem = con.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
    print('qid', qid, 'rid', rid)
    print('  IMG_RE 数:', len(A.IMG_RE.findall(stem)))
    print('  【IMG: 数:', stem.count('【IMG:'))
    print('  首 120 字:', stem[:120].replace('\n', ' '))
