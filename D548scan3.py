# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT id,resource_id,qtype,answer,analysis,stem FROM questions
    WHERE pickable=1 AND has_answer=1 AND answer IS NOT NULL AND answer<>''
    AND qtype IN ('fill','solve')""").fetchall()
# 合法答案字符: 汉字/数字/字母/比较符/图形/运算/希腊字母/√×
valid=re.compile(r'[0-9A-Za-z一-鿿><=≥≤≠△○□☆◇▽◆◇αβγθδλμρστφχψω＋－×÷√×±]')
def crush(a):
    a=a or ''
    return not valid.search(a)
crush=[r for r in rows if crush(r['answer'])]
print('纯标点/占位塌陷:',len(crush))
print('题型:',Counter(r['qtype'] for r in crush))
print('analysis 空:',sum(1 for r in crush if not (r['analysis'] or '').strip()),
      ' 非空:',sum(1 for r in crush if (r['analysis'] or '').strip()))
print('rid top:',Counter(r['resource_id'] for r in crush).most_common(10))
for r in crush[:30]:
    print('  #%d rid%s [%s] ans=%r ana空=%d stem=%r'%(r['id'],r['resource_id'],r['qtype'],r['answer'],0 if (r['analysis'] or '').strip() else 1,(r['stem'] or '')[:38]))
db.close()
