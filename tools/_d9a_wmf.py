import sys, struct, os, collections
sys.stdout.reconfigure(encoding='utf-8')
def wmf_records(path):
    b = open(path, 'rb').read()
    # placeable header?
    off = 0
    if b[:4] == b'\xd7\xcd\xc6\x9a':
        off = 22
    off += 18  # WMF header
    recs = []
    while off + 6 <= len(b):
        size, func = struct.unpack_from('<IH', b, off)
        if size < 3: break
        params = b[off + 6: off + size * 2]
        recs.append((func, params))
        off += size * 2
        if func == 0: break
    return recs
p = r'E:\jin\netclass\data\media\31777\p31777_072.wmf'
print('存在', os.path.exists(p), os.path.getsize(p))
recs = wmf_records(p)
cnt = collections.Counter(hex(f) for f, _ in recs)
print('记录数', len(recs))
print('记录类型 TOP:', cnt.most_common(10))
for f, pr in recs:
    if f in (0x0A32, 0x0521):   # ExtTextOut / TextOut
        print(hex(f), len(pr), pr[:60])
