import sqlite3, re, csv, os
db=r'E:\jin\netclass\data\app.db'
c=sqlite3.connect(db,timeout=180); c.text_factory=str; cur=c.cursor()
cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.qtype,
  substr(replace(q.stem,char(10),' '),1,60), substr(replace(q.answer,char(10),' '),1,120),
  length(trim(q.answer)), q.pickable, coalesce(q.opts_bad,0), coalesce(q.options,'[]')
  from questions q join resources r on r.id=q.resource_id
  where coalesce(q.has_answer,0)=0 and length(trim(coalesce(q.answer,'')) )>0""")
rows=cur.fetchall()
PH={'见解析','略','无','解析','详解','答案','略解','答案见解析','答案略','略。','见详解','祥解','解答','答案：略'}
def tag(ans,stem,qtype,opts,opts_bad):
    a=ans.strip(); n=len(a)
    if a in PH or a.startswith('见解析') or a.startswith('答案见解析'): return 'P1_占位词(见解析/略)','无实际答案，保持不可练'
    if '【IMG:' in a: return 'P2_答案在图片','需人工看原卷，暂不可练'
    s=stem.strip()
    if n>15 and s and (a==s or s[:20] in a or a[:20] in s): return 'P3_答案抄题干','清空答案，标 cond_bad'
    if re.fullmatch(r'[A-Da-d]\s*[．.、]?', a):
        if qtype=='choice' and opts.strip() not in ('','[]') and not opts_bad: return 'A1_选择题字母+有选项','可回补 has_answer=1'
        if qtype=='choice': return 'A2_选择题字母+无可用选项','选项不可用，不能练；需按卷重取选项'
        return 'A3_字母但非选择题','疑似串位，需看原卷'
    if re.search(r'^\s*\d+\s*[．.、]', a) or re.search(r'\n\s*\d+\s*[．.、]', a): return 'P4_答案含题号串位','按卷重解或清空'
    if n<=3 and re.fullmatch(r'[\d\.\-/+（）()]+', a): return 'B1_极短数字','可作填空答案候选，需按题型抽检'
    if n<=3: return 'B2_极短其它','疑似串位，需看原卷'
    if n<=10: return 'C1_短答案4-10字','大多是有效答案，可抽检后回补'
    return 'C2_长解答','大多是有效解答，可抽检后回补'
out=r'E:\jin\netclass\data\export\答案未标记_分类清单_20261205.csv'
os.makedirs(os.path.dirname(out),exist_ok=True)
from collections import Counter
cnt=Counter(); pk=Counter()
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题型','题干前60','答案前120','答案长度','分类','建议动作','可挑','选项坏'])
    for r in rows:
        t,act=tag(r[8],r[7],r[6],r[12],r[11])
        cnt[t]+=1; pk[t]+=r[10] or 0
        w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[9],t,act,r[10],r[11]])
print('总数',len(rows),'->',out)
for k,v in cnt.most_common(): print(f'{k:28s}{v:7d}  其中池内{pk[k]:6d}')
