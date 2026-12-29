# -*- coding: utf-8 -*-
import sys, os, json, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db, ingest

RID = 733014
fp = sorted([os.path.join(r"E:\jin\netclass\data\backup", f) for f in os.listdir(r"E:\jin\netclass\data\backup") if f.startswith("卷733014_闸门测试前")])[-1]
rows = json.load(open(fp, encoding="utf-8"))
qs = []
for i, x in enumerate(rows, 1):
    qs.append({'seq': i, '_num': x.get('src_seq') or i, 'qtype': x['qtype'], 'stem': x['stem'],
               'options': json.loads(x['options'] or '[]'), 'answer': '', 'analysis': '',
               'points': json.loads(x['points'] or '[]'), 'score': x['score'],
               'images': json.loads(x['images'] or '[]'), 'has_answer': 0})

print("=== A. 直接打闸门：save_questions(status=noanswer, 0 答案) ===")
print("传入题数", len(qs), "带答案", sum(1 for q in qs if q['has_answer']))
ret = ingest.save_questions(RID, qs, 'noanswer', '测试：卷面 9 题，0 带答案', quality=44)
print("返回:", ret)
conn = sqlite3.connect(r"E:\jin\netclass\data\app.db"); conn.row_factory = sqlite3.Row
rr = conn.execute("SELECT parse_status,question_count,answer_count,quality,parse_msg FROM resources WHERE id=?", (RID,)).fetchone()
print("resources: status=%s 题=%s 答案=%s 质=%s" % (rr['parse_status'], rr['question_count'], rr['answer_count'], rr['quality']))
print("  msg:", rr['parse_msg'])
print("questions 实际:", conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (RID,)).fetchone()[0])

print("\n=== B. parse_one 对 noanswer 卷：应直接返回已解析 ===")
print(ingest.parse_one(RID))

# ---- 恢复存量 ----
for x in rows:
    conn.execute("""INSERT INTO questions(id,resource_id,seq,src_seq,qtype,stem,options,answer,analysis,points,score,difficulty,images,has_answer,opts_bad,cond_bad,cond_reason,pickable,kp,txt_bad,txt_reason,sub)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                 (x['id'], x['resource_id'], x['seq'], x.get('src_seq'), x['qtype'], x['stem'], x['options'], x['answer'],
                  x['analysis'], x['points'], x['score'], x['difficulty'], x['images'], x['has_answer'],
                  x.get('opts_bad'), x.get('cond_bad'), x.get('cond_reason'), x['pickable'], x.get('kp'),
                  x.get('txt_bad'), x.get('txt_reason'), x.get('sub')))
conn.execute("UPDATE resources SET parse_status='noanswer', question_count=?, answer_count=? WHERE id=?", (len(rows), sum(1 for x in rows if x['has_answer']), RID))
conn.commit()
print("\n已恢复存量：题", conn.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (RID,)).fetchone()[0])
conn.close()

print("\n=== C. src_seq 取值验证：只解析 6192，不写库 ===")
import parser
r = db.q1("SELECT * FROM resources WHERE id=6192")
status, qs2, msg, quality = parser.parse_resource(r)
print("解析结果: status=%s 题=%d 质=%s" % (status, len(qs2), quality))
print("  seq → _num（原卷题号）:")
pairs = [(q['seq'], q.get('_num')) for q in qs2]
print("  ", pairs)
d = [p for p in pairs if p[1] != p[0]]
print("  两者不同的题:", d if d else "无（题号连续，src_seq 与 seq 相同）")

