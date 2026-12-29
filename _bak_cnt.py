# -*- coding: utf-8 -*-
import db
with db.db() as c:
    print('bak行数', c.execute('select count(*) from _absorb_bak').fetchone()[0])
