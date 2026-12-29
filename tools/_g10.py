import sqlite3,re,sys
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
r=cur.execute("select id,stem,answer,analysis,qtype from questions where id=1948983").fetchone()
print('STEM:',repr(r[1])); print('ANS:',repr(r[2])); print('ANA:',repr((r[3] or '')[:300]))
rows=cur.execute("""select q.id,q.answer,q.analysis from questions q join resources r on r.id=q.resource_id
  where q.pickable=1 and coalesce(q.has_answer,0)=0 and length(trim(q.answer))>0
  and length(trim(q.answer))<=3 and trim(q.answer) glob '[0-9./+-]*'""").fetchall()
hit=0; noana=0; miss=[]
for qid,a,ana in rows:
    a=(a or '').strip().rstrip('．。.')
    ana=ana or ''
    if not ana.strip(): noana+=1; continue
    # 答案在解析中出现，且解析里答案后紧跟结论词（故/答案/所以/＝）
    if re.search(r'(?:故|所以|答案[:：是为]?|＝|=)\s*'+re.escape(a)+r'(?![\d.])', ana): hit+=1
    else: miss.append(qid)
print('B1 池内',len(rows),'解析可印证',hit,'无解析',noana,'不匹配',len(miss))
print('不匹配前10',miss[:10])
