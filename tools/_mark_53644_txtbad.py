# -*- coding: utf-8 -*-
"""把 53644 那 10 条题干残缺题落到 questions.txt_bad / txt_reason（模板按这两个字段标红）"""
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
R = {'631': '分式丢行（0.4x＋0.90.03x＋0.02x－5）',
     '632': '分式丢行（同上，与 631 同题干）',
     '633': '分式丢行（0.4x＋0.90.1x－0.50.03＋0.02x）',
     '634': '分式丢行（同上，与 633 同题干）',
     '642': '分式丢行（0.2x＋0.450.015＋0.01x）',
     '643': '分式丢行（同上，与 642 同题干）',
     '671': '分式丢行（3x－1.14x－0.20.16－0.7x）',
     '672': '分式丢行（同上，与 671 同题干）',
     '859': '方程组丢行（1995x＋1997y＝5989 只留一式的左半）',
     '860': '方程组丢行（同上，与 859 同题干）'}
for s, why in R.items():
    n = con.execute("UPDATE questions SET txt_bad=1, txt_reason=? WHERE resource_id=53644 AND seq=?",
                    (why, int(s))).rowcount
    print('seq%-4s → %d 行' % (s, n))
con.commit()
print('\n53644 txt_bad=1 共',
      con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=53644 AND txt_bad=1').fetchone()[0])
print('这 10 条 pickable 应全为 0:',
      [r for r in con.execute("""SELECT seq,pickable FROM questions WHERE resource_id=53644
                                 AND seq IN (631,632,633,634,642,643,671,672,859,860)""")])
