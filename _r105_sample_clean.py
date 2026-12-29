# -*- coding: utf-8 -*-
"""P1 clean 桶误伤复核抽样：回库取在池原文，导出供人工核对，不改库。"""
import sqlite3, os, csv, re, random, datetime
ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
EXP = os.path.join(ROOT, 'data', 'export')
TODAY = datetime.date.today().strftime('%Y%m%d')
DET = os.path.join(EXP, f'_r105_G7病害明细_{TODAY}.csv')

# 读明细，取在池 clean 桶
clean = {}
with open(DET, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['在池'] != '是': continue
        if r['动作'] != 'clean': continue
        clean.setdefault(r['桶码'], []).append((int(r['题目id']), int(r['资源id']), int(r['seq']), r['题型']))

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
out = os.path.join(EXP, f'_r105_P1抽样复核_{TODAY}.csv')
random.seed(42)
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['桶码','题目id','rid','seq','题型','题干','答案','解析全文'])
    for b, lst in sorted(clean.items()):
        sample = lst if len(lst) <= 25 else random.sample(lst, 25)
        for qid, rid, seq, qt in sample:
            row = c.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
            if not row: continue
            w.writerow([b, qid, rid, seq, qt,
                        (row['stem'] or '').replace('\n',' ⏎ '),
                        (row['answer'] or '').replace('\n',' ⏎ '),
                        (row['analysis'] or '').replace('\n',' ⏎ ')])
        print(b, '在池', len(lst), '抽样', len(sample))
c.close()
print('导出', out)
