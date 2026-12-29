# -*- coding: utf-8 -*-
"""R06 处置：197 条题干图含答案 → 出池 + 标记 + 备份，台账口径限定在池"""
import csv, os, sys, json, sqlite3, time
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
D = os.path.join(ROOT, 'data', 'app.db')
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'R06_分型_20261211.csv'), encoding='utf-8-sig')))
c = sqlite3.connect(D); c.row_factory = sqlite3.Row
now = time.strftime('%Y-%m-%d %H:%M:%S')
c.execute("""CREATE TABLE IF NOT EXISTS _r06_bak_20261211(
  qid INTEGER PRIMARY KEY, rid INTEGER, img TEXT, old_json TEXT, note TEXT, at TEXT)""")
n_in, n_gone, n_out = 0, 0, 0
for r in rows:
    qid = int(r['题id'])
    q = c.execute('SELECT id,resource_id,stem,answer,has_answer,pickable FROM questions WHERE id=?', (qid,)).fetchone()
    if not q:
        n_gone += 1
        continue
    n_in += 1
    c.execute("INSERT OR REPLACE INTO _r06_bak_20261211 VALUES(?,?,?,?,?,?)",
              (qid, q['resource_id'], r['图名'],
               json.dumps({'stem': q['stem'], 'answer': q['answer'],
                           'has_answer': q['has_answer'], 'pickable': q['pickable']}, ensure_ascii=False),
               '题干图内含答案/解析（图=%s，OCR=%s）' % (r['图名'], (r['OCR'] or '')[:60]), now))
    if not q['pickable']:
        continue
    c.execute('UPDATE questions SET pickable=0 WHERE id=?', (qid,))
    n_out += 1
c.commit()
print('名单 %d 条：在库 %d、已删 %d、本次出池 %d' % (len(rows), n_in, n_gone, n_out))

# flags
for r in rows:
    qid = int(r['题id'])
    if not c.execute('SELECT 1 FROM questions WHERE id=?', (qid,)).fetchone():
        continue
    d = ('题干配图里印着答案/解析（图 %s），学员一眼可见答案，出池不参与组卷。'
         '图内红字块 %s、黑字块 %s、红字最低位置 %s；OCR：%s') % (
        r['图名'], r['红块数'], r['黑块数'], r['红字最低位置'], (r['OCR'] or '')[:80])
    rid = int(r['卷id'])
    c.execute("INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) VALUES(?,?,?,?,?,?,?,?)"
              " ON CONFLICT(qid,flag) DO UPDATE SET detail=excluded.detail, detected_at=excluded.detected_at, active=1",
              (qid, rid, 'issue_r06_block', 2, d[:300], now, 'review', 1))
c.commit()

# 台账口径
reg = c.execute("SELECT judge_sql,status FROM issue_registry WHERE code='R06'").fetchone()
sql = reg['judge_sql'] or ''
if 'pickable' not in sql:
    sql = sql.rstrip().rstrip(';') + ' AND pickable=1'
c.execute("UPDATE issue_registry SET judge_sql=?, status=?, last_scan_at=? WHERE code='R06'",
          (sql,
           '已处置 197 题：题干配图里印着答案或解析（部分还是相邻题的图文错配），'
           '纯文本无法还原、裁图无法保证不误伤，统一出池并打 issue_r06_block，备份 _r06_bak_20261211 可回滚；'
           '入库闸门新增图像级复核，新解析题若题干图命中红字答案判据只打标记不出池，交检查页人工过',
           now))
c.commit()
print('台账口径已改：', sql[-60:])
c.close()
