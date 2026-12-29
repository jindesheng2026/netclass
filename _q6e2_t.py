import sys
sys.path.insert(0, r"E:\jin\netclass")
import app
tests = [u"若 (1)/(2)x+□=0", u"若 1/2x+□=0", u"若 1/2 x+□=0", u"若 (1)/(2) x+□=0", u"若 (1)/(2a)x+□=0"]
with app.app.test_request_context("/"):
    for t in tests:
        print(repr(t), "=>", str(app.render_q(t, 732706)))
