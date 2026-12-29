# -*- coding: utf-8 -*-
"""全库校验：question.images 引用的文件是否缺失或 0 字节

用法：python tools\_imgref_audit.py
"""
import os, re, json, sqlite3, collections

APP = r"E:\jin\netclass"
MEDIA = os.path.join(APP, "data", "media")
STEM_IMG = re.compile(r'【IMG:([^】]+)】')


def main():
    con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
    cur = con.execute("select id, resource_id, images, stem from questions")
    miss = collections.Counter()
    zero = collections.Counter()
    miss_q = []
    zero_q = []
    n_ref = 0
    n_q = 0
    for qid, rid, imgs, stem in cur:
        n_q += 1
        arr = []
        try:
            arr = json.loads(imgs or '[]')
        except Exception:
            arr = []
        if not arr:
            arr = STEM_IMG.findall(stem or '')
        if not arr:
            continue
        for fn in arr:
            n_ref += 1
            fp = os.path.join(MEDIA, str(rid), os.path.basename(fn))
            if not os.path.exists(fp):
                miss[(rid, fn)] += 1
                miss_q.append((qid, rid, fn))
            elif os.path.getsize(fp) == 0:
                zero[(rid, fn)] += 1
                zero_q.append((qid, rid, fn))
    print("扫描 %d 题 / %d 条图引用" % (n_q, n_ref))
    print("缺失 %d 条（%d 个文件 / %d 卷 / %d 题）"
          % (sum(miss.values()), len(miss), len({k[0] for k in miss}),
             len({q[0] for q in miss_q})))
    print("0 字节 %d 条（%d 个文件 / %d 卷 / %d 题）"
          % (sum(zero.values()), len(zero), len({k[0] for k in zero}),
             len({q[0] for q in zero_q})))
    print("\n0 字节按卷 top20:")
    for (rid, fn), c in zero.most_common(0):
        pass
    byvol = collections.Counter()
    for qid, rid, fn in zero_q:
        byvol[rid] += 1
    for rid, c in byvol.most_common(20):
        print("   卷 %-8s %d 条" % (rid, c))
    print("\n缺失按卷 top20:")
    byvol2 = collections.Counter()
    for qid, rid, fn in miss_q:
        byvol2[rid] += 1
    for rid, c in byvol2.most_common(20):
        print("   卷 %-8s %d 条" % (rid, c))
    con.close()


if __name__ == '__main__':
    main()
