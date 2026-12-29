# -*- coding: utf-8 -*-
import sqlite3
DB = r'file:E:\jin\netclass\data\app.db?mode=ro'
c = sqlite3.connect(DB, uri=True)
G = "r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')"
rows = c.execute("""SELECT SUM(r.question_count), SUM(r.answer_count), COUNT(*)
    FROM resources r WHERE """ + G + """ AND COALESCE(r.answer_count,0)>0
    AND EXISTS(SELECT 1 FROM questions q WHERE q.resource_id=r.id AND q.pickable=1 AND q.has_answer=0)""").fetchone()
print('可救卷 %d 份：题 %d，已有答案 %d，回填率 %.1f%%' % (rows[2], rows[0] or 0, rows[1] or 0,
      100.0 * (rows[1] or 0) / max(rows[0] or 1, 1)))
rows2 = c.execute("""SELECT SUM(r.question_count), SUM(r.answer_count), COUNT(*)
    FROM resources r WHERE """ + G + """ AND COALESCE(r.answer_count,0)=0
    AND EXISTS(SELECT 1 FROM questions q WHERE q.resource_id=r.id AND q.pickable=1 AND q.has_answer=0)""").fetchone()
print('整卷无答案卷 %d 份：题 %d，答案 %d' % (rows2[2], rows2[0] or 0, rows2[1] or 0))