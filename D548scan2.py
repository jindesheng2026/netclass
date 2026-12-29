# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,qtype,answer,analysis,stem FROM questions
    WHERE pickable=1 AND has_answer=1 AND answer IS NOT NULL AND answer<>''
    AND qtype IN ('fill','solve')""").fetchall()
# 真塌陷: 去掉序号/汉字/数字/字母后为空, 即答案只剩标点/占位/空白
def is_crush(a):
    a=a or ''
    if re.search(r'[①②③④⑤⑥⑦⑧⑨⑩]',a): return False  # 序号合法
    if re.search(r'[0-9A-Za-z一-鿿]',a): return False      # 含有效字
    return True
crush=[r for r in rows if is_crush(r['answer'])]
print('fill/solve 在池 has_answer=1:',len(rows))
print('真塌陷(纯标点/占位,无序号数字汉字):',len(crush))
print('题型:',Counter(r['qtype'] for r in crush))
print('analysis 空:',sum(1 for r in crush if not (r['analysis'] or '').strip()),
      ' 非空:',sum(1 for r in crush if (r['analysis'] or '').strip()))
print('rid top:',Counter(r['resource_id'] for r in crush).most_common(10))
for r in crush[:25]:
    print('  #%d rid%s [%s] ans=%r ana空=%d stem=%r'%(r['id'],r['resource_id'],r['qtype'],r['answer'],0 if (r['analysis'] or '').strip() else 1,(r['stem'] or '')[:40]))
db.close()
