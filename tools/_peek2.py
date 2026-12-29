import re, collections
BAD = re.compile(r"【IMG[^:：】]{1,8}[:：]")
TOKEN = re.compile(r"[A-Za-z0-9_.\-]+")
seg = "【IMG:\n（1）根据减法的性质计算；\n（2）根据减法的性质计算；\n（3）先通分"
rest = seg[5:]
print("rest", repr(rest[:10]))
i = 0
while i < len(rest) and i < 8 and rest[i] not in ":：】":
    i += 1
j = i
while j < len(rest) and rest[j] not in ":：】":
    j += 1
head_end = j + 1 if (j < len(rest) and rest[j] in ":：") else i
body = rest[head_end:]
print("body", repr(body[:12]))
m = TOKEN.match(body)
print("token", m.group(0) if m else None)
