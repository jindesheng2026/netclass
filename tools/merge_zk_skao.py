# -*- coding: utf-8 -*-
"""把 D:\\资料库\\01 教学资源 下所有「校考真题」目录并入同级「统考真题」

用法: python tools/merge_zk_skao.py dry|run
规则：
  - 同级没有「统考真题」→ 整目录改名（最快，不改文件名）
  - 同级已有「统考真题」→ 逐文件移入；目标已存在同名文件时，源文件改名「原名_校考.扩展名」再移入
    （105 个同名里 101 个大小不同，一律保留、不覆盖、不删除）
输出映射 data/_zk_merge_map.json（old -> new），供更新 resources.path 用
"""
import os, sys, json, shutil

ROOT = r'D:\资料库\01 教学资源'
MAP = r'E:\jin\netclass\data\_zk_merge_map.json'


def collect():
    srcs = []
    for r, ds, fs in os.walk(ROOT):
        if os.path.basename(r) == '校考真题':
            srcs.append(r)
            ds[:] = []
    return sorted(srcs)


def prune_empty(path):
    """删除空目录（自底向上）"""
    for r, ds, fs in os.walk(path, topdown=False):
        if not os.listdir(r):
            os.rmdir(r)


def main():
    run = len(sys.argv) > 1 and sys.argv[1] == 'run'
    srcs = collect()
    mapping, renamed, moved, conflicts = {}, [], 0, 0
    for s in srcs:
        dst = os.path.join(os.path.dirname(s), '统考真题')
        if not os.path.exists(dst):
            if run:
                os.rename(s, dst)
            for r, ds, fs in os.walk(s):
                for f in fs:
                    old = os.path.join(r, f)
                    mapping[old] = os.path.join(dst, os.path.relpath(old, s))
            moved += 1
            renamed.append((s, dst))
            continue
        for r, ds, fs in os.walk(s):
            for f in fs:
                old = os.path.join(r, f)
                rel = os.path.relpath(old, s)
                t = os.path.join(dst, rel)
                if os.path.exists(t):
                    base, ext = os.path.splitext(t)
                    t = base + '_校考' + ext
                    n = 2
                    while os.path.exists(t):
                        t = '%s_校考%d%s' % (base, n, ext); n += 1
                    conflicts += 1
                if run:
                    os.makedirs(os.path.dirname(t), exist_ok=True)
                    shutil.move(old, t)
                mapping[old] = t
                moved += 1
        if run:
            prune_empty(s)
    json.dump(mapping, open(MAP, 'w', encoding='utf-8'), ensure_ascii=False)
    print('%s：%d 个校考真题目录、%d 个文件' % ('已执行' if run else 'dry', len(srcs), moved))
    print('  整目录改名 %d 个；逐文件移入时改名保留 %d 个' % (len(renamed), conflicts))
    print('  映射写入 %s' % MAP)


if __name__ == '__main__':
    main()
