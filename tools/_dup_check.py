# -*- coding: utf-8 -*-
u"""卷内重复题统计：同卷内 stem（去空白）与 options 完全相同 = 真重复"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
q = """SELECT count(*), sum(n-1) FROM (
  SELECT resource_id,
         replace(replace(coalesce(stem,''),' ',''),char(10),'') k1,
         replace(replace(coalesce(options,''),' ',''),char(10),'') k2,
         count(*) n
  FROM questions
  WHERE pickable=1 AND length(coalesce(stem,''))>=12
  GROUP BY resource_id, k1, k2 HAVING n>1)"""
g, extra = c.execute(q).fetchone()
print(u'严格重复（题干+选项全等）组数 %s，多余条数 %s' % (g, extra))
q2 = """SELECT count(*), sum(n-1) FROM (
  SELECT resource_id,
         replace(replace(substr(coalesce(stem,''),1,60),' ',''),char(10),'') k1,
         count(*) n
  FROM questions
  WHERE pickable=1 AND length(coalesce(stem,''))>=20
  GROUP BY resource_id, k1 HAVING n>1)"""
g2, extra2 = c.execute(q2).fetchone()
print(u'前60字相同组数 %s，多余条数 %s' % (g2, extra2))
