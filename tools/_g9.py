import sqlite3,re,sys
sys.stderr=open('nul','w')
import fitz
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.path,r.ext,q.stem,q.answer from questions q join resources r on r.id=q.resource_id
  where q.pickable=1 and coalesce(q.has_answer,0)=0 and length(trim(q.answer))>0
  and length(trim(q.answer))<=3 and trim(q.answer) glob '[0-9./+-]*'""").fetchall()
print('B1 池内',len(rows))
# 高置信子集：题干只有一个空、无多小问、以 = / ＝ 结尾
hi=[]
for r in rows:
    s=re.sub(r'\s+',' ',r[4] or '')
    a=(r[5] or '').strip()
    if re.search(r'[（(]\s*[12]\s*[）)]', s): continue
    if not re.search(r'[=＝]\s*[．。\.]?\s*$', s): continue
    if not re.fullmatch(r'-?\d+(\.\d+)?|[+-]?\d+/\d+', a): continue
    hi.append(r)
print('高置信（单空+=结尾+纯数值答案）',len(hi),'涉及卷',len({r[1] for r in hi}))
# 核对 737816
rid=None
for r in rows:
    if r[1]==737816: rid=r; break
print('737816:',rid[0], repr(rid[5]), rid[2][-60:], rid[3])
doc=fitz.open(rid[2])
for i,p in enumerate(doc):
    t=p.get_text('text')
    if '化简' in t:
        print('page',i+1,'命中')
        p.get_pixmap(dpi=170).save(r'E:\jin\netclass\data\export\_p737816.jpg')
        print(t[:600].replace('\n',' | '))
        break
