# -*- coding: utf-8 -*-
u"""R02 剩余存量处置：把 answer 里的【知识点】【难度】【分析】等元信息段从答案里摘出来，
   能保留答案本体的留本体；本体没有就从 analysis 里抽「故答案为 X / 答案：X / 答案是 X」；
   两者都没有就出池（宁缺勿错）。元信息不丢，搬到 analysis 前面。
   预演不加 --go。
"""
import os, sys, sqlite3, re, json, datetime
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import issue_scan as IS

DB = os.path.join(ROOT, 'data', 'app.db')
BAK = '_r02b_bak_20261211'
GO = '--go' in sys.argv
MARK = re.compile(u'【知识点】|【考点】|【分析】|【解答】|【详解】|【点睛】|【难度】|【专题】|【标注】|（解析版）|（学生版）|（含答案）')
FROM_ANA = re.compile(u'(?:故答案为|故答案选|正确答案是|正确答案为|故选)\\s*[：:]?\\s*([^\\s，,。；;：:]{1,12})')


def split_ans(a):
    """返回 (答案本体, 元信息段)"""
    a = (a or '')
    m = MARK.search(a)
    if not m:
        return a.strip(), ''
    head = a[:m.start()]
    tail = a[m.start():]
    head = re.sub(u'[\\s|、，,。;；:：]+', '', head)
    # 前段必须是「答案样」的短文本，长段落说明是解析落进了 answer
    if 0 < len(head) <= 22:
        return head, tail.strip()
    return '', tail.strip()


def main():
    c = sqlite3.connect(DB, timeout=120)
    c.row_factory = sqlite3.Row
    rows = c.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
    plan, stat = [], {'keep': 0, 'from_ana': 0, 'drop': 0}
    for r in rows:
        if not IS.py_r02_hold(r['stem'], r['answer'], r['analysis']):
            continue
        body, meta = split_ans(r['answer'])
        ana = (r['analysis'] or '').strip()
        if body:
            stat['keep'] += 1
            plan.append((r['id'], r['resource_id'], body, (meta + '\n' + ana).strip(), 'keep'))
            continue
        m = FROM_ANA.search(ana)
        if m:
            v = re.sub(u'[。．.，,；;]+$', '', m.group(1))
            if v and not v.startswith(u'【') and not re.match(u'^[（(]\\d{1,2}[）)]$', v):
                stat['from_ana'] += 1
                plan.append((r['id'], r['resource_id'], v, (meta + '\n' + ana).strip(), 'from_ana'))
                continue
        stat['drop'] += 1
        plan.append((r['id'], r['resource_id'], '', ana, 'drop'))
    print(u'R02 剩余 %d 条：保留本体 %d / 从解析抽 %d / 抽不到出池 %d'
          % (len(plan), stat['keep'], stat['from_ana'], stat['drop']))
    for p in plan[:8]:
        print(u'  #%s [%s] ans→%s' % (p[0], p[4], (p[2] or '(空)')[:40]))
    if not GO:
        print(u'预演，未写库。加 --go 执行。')
        return
    c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
    for qid, rid, ans, ana, how in plan:
        c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (qid,))
        if how == 'drop':
            # 抽不到答案：不删题，清空答案并标「待补」，学员端会灰显
            c.execute('UPDATE questions SET answer=?, analysis=?, has_answer=0 WHERE id=?',
                      ('', (meta + '\n' + ana).strip(), qid))
        else:
            c.execute('UPDATE questions SET answer=?, analysis=?, has_answer=1 WHERE id=?', (ans, ana, qid))
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                  (qid, rid, 'R02', how, u'答案里的元信息段搬到解析；%s' % how, 2,
                   datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    c.commit()
    print(u'已处理 %d 条，备份 %s' % (len(plan), BAK))


if __name__ == '__main__':
    main()
