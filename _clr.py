# -*- coding: utf-8 -*-
import db
with db.db() as c:
    c.execute('DROP TABLE IF EXISTS _absorb_bak')
print('bak cleared')
