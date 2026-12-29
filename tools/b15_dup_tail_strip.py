# -*- coding: utf-8 -*-
"""
B15 解析整段双遍/蓝本副本段剥离（20261218 首批 40 条）。

结构：analysis = 前半简式解答 + 后半蓝本格式副本段（同一道题重抄一遍，
块标记为首个 【分析】【详解】【解答】【解析】【考点】【点评】【点睛】【知识点】【难度】）。
剥离口径：从首个蓝本块标记处截断，保留前半解答；【答案】块不作为副本起点（答案块留在前半）。

护栏（不符则跳过，不写库）：pickable==1 在池；golden_truth=0；answers 绑定=0；
非豁免清单；前半去 IMG 后 ≥15 字。写库前先 --dry，小批试跑 golden 持平后全量。

用法：
  python tools/b15_dup_tail_strip.py            # dry 终核（只读）
  python tools/b15_dup_tail_strip.py --apply    # 写库（备份 _outside_fix_bak，留痕 q_review_log）
  LIMIT=5 python tools/b15_dup_tail_strip.py --apply   # 小批试跑前 N 条
"""
import sqlite3, os, sys, io, re, time
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
APPLY="--apply" in sys.argv
LIMIT=int(os.environ.get("LIMIT","0"))
EXEMPT={1203066,1202862,1048129,143400,807060}
# 本轮已剥离清单（b15_dup_tail 留痕 40）。后续新批次替换为新候选 qid 列表。
WRITABLE=[2171166,2171167,2171168,2172138,2172758,2172777,2174505,2174716,2174898,
2201710,2201712,2206137,2206277,2205997,2207116,2207126,2207166,2211884,2211899,
2212341,2211945,2216975,2216460,2220023,2220083,2220143,2220160,2220258,2222002,
2222016,2222257,2222271,2222468,
2171692,2179095,2179107,2206843,2208205,2220213,2220777]
MARK=re.compile(r'【(分析|详解|解答|解析|考点|点评|点睛|知识点|难度)】')
IMG=re.compile(r'【IMG:[^】]+】')
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
if APPLY:
    con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
     qid INTEGER,rid INTEGER,act TEXT,field TEXT,old_val TEXT,at TEXT)""")
now=time.strftime("%Y-%m-%d %H:%M:%S")
if LIMIT: WRITABLE=WRITABLE[:LIMIT]
ok=[]; bad=[]
for qid in WRITABLE:
    q=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: bad.append((qid,'缺失')); continue
    g=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(qid,)).fetchone()[0]
    a=con.execute("SELECT count(*) FROM answers WHERE question_id=?",(qid,)).fetchone()[0]
    ana=q['analysis'] or ''
    m=MARK.search(ana)
    if not m: bad.append((qid,'无副本标记')); continue
    head=ana[:m.start()].rstrip(' \n；;，,．')
    head_txt=IMG.sub('',head)
    reasons=[]
    if q['pickable']!=1: reasons.append('非在池')
    if g: reasons.append(f'golden{g}')
    if a: reasons.append(f'answers{a}')
    if qid in EXEMPT: reasons.append('豁免')
    if len(head_txt)<15: reasons.append(f'前半过短{len(head_txt)}')
    if reasons: bad.append((qid,'/'.join(reasons))); continue
    ok.append((qid,q['resource_id'],len(ana),len(head),m.group(1),head_txt[:40]))
    if APPLY:
        con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
            (qid,q['resource_id'],"b15_dup_tail","analysis",ana,now))
        con.execute("UPDATE questions SET analysis=? WHERE id=?",(head,qid))
        con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
            VALUES(?,?,?,?,?,?,?)""",
            (qid,q['resource_id'],"OUTFIX","b15_dup_tail","剥离蓝本副本重抄段；保留前半解答",2,now))
if APPLY: con.commit()
print('可写',len(ok),'护栏不符',len(bad))
for x in ok: print('OK',x[0],'rid',x[1],f'{x[2]}->{x[3]}','@'+x[4],'|',x[5])
for x in bad: print('BAD',x[0],x[1])
con.close()
