# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
q = lambda s: c.execute(s).fetchall()
print("化学 qtype:", q("SELECT qtype, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' GROUP BY 1 ORDER BY 2 DESC"))
print("化学 solve 学段:", q("SELECT r.stage, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1"))
print("化学 solve 年级:", q("SELECT r.grade, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1 ORDER BY 2 DESC"))
print("化学 solve 现有sub:", q("SELECT IFNULL(q.sub,'(空)'), COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1"))
print("物理 solve 现有sub:", q("SELECT IFNULL(q.sub,'(空)'), COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='物理' AND q.qtype='solve' GROUP BY 1"))
print("化学 solve 已解析状态:", q("SELECT r.parse_status, COUNT(*) FROM questions q JOIN resources r ON r.id=q.resource_id WHERE r.subject='化学' AND q.qtype='solve' GROUP BY 1"))
