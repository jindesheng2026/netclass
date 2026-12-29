# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import app as A

with A.app.test_request_context("/"):
    r = A.render_q("【IMG:p742666_p2_5.png】", 742666, opt=True)
    print("opt 渲染:", repr(str(r))[:400])
    r2 = A.render_q("【IMG:p742666_p2_5.png】", 742666)
    print("\n非opt 渲染:", repr(str(r2))[:400])
