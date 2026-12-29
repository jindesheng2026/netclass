# -*- coding: utf-8 -*-
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import db, parser, textkit

print("=== C2. 6192 重解析（keep_num 已开）===")
r = db.q1("SELECT * FROM resources WHERE id=6192")
status, qs, msg, quality = parser.parse_resource(r)
print("status=%s 题=%d 质=%s | %s" % (status, len(qs), quality, msg))
for q in qs:
    print(f"  seq{q['seq']:>2} src{q.get('_num')} {q['qtype']:<6} {'答' if q.get('has_answer') else '—'} {(q['stem'] or '')[:34]}")

print("\n=== 6192 答案区诊断 ===")
lines, _ = textkit.extract_text_lines(r['path'], os.path.join(parser.MEDIA_DIR, '6192'), 'diag', subsup=False)
print("行数", len(lines))
ANS_HEAD = re.compile(r'^\s*(参考答案|答案与解析|答案解析|【答案】|答案)\s*[:：]?\s*$')
n_head = sum(1 for x in lines if re.match(r'^\s*\d{1,3}\s*[.．、]\s*【答案】', x))
n_inline = sum(1 for x in lines if '【答案】' in x) - n_head
print("n_head（数字.【答案】起行）=", n_head, " n_inline（跟在题干后）=", n_inline)
idx = parser.detect_answer_start(lines)
print("detect_answer_start =", idx)
if idx is not None:
    for x in lines[idx:idx+6]:
        print("   >", x[:70])
