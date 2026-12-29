# -*- coding: utf-8 -*-
import db
r=db.q1('select * from resources where id=16487')
print([k for k in r.keys()])
