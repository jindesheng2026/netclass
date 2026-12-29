# -*- coding: utf-8 -*-
"""把 root 下所有名为 <src> 的目录并入同级 <dst>（同名目录合并工具，通用版）

用法:
  python tools/merge_same_dirs.py --root "D:\\资料库\\01 教学资源" --src 专项突破 --dst 专项训练 dry|run
规则：
  - 同级没有 <dst> → 整目录改名
  - 同级已有 <dst> → 逐文件移入；目标已存在同名文件时，源文件改名「原名_<src>.扩展名」再移入
    （不覆盖、不删除；同名文件是否同一份由人工判断，工具只保证不丢）
输出 data/_merge_<src>_to_<dst>.json 映射（old -> new），供更新 resources.path 用。
注意：必须先遍历取文件清单，再 rename —— rename 之后用旧路径 walk 会返回空。
"""
import os, sys, json, shutil

MAP_DIR = r'E:\jin\netclass\data'


def arg(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def collect(root, name):
    out = []
    for r, ds, fs in os.walk(root):
        if os.path.basename(r) == name:
            out.append(r)
            ds[:] = []
    return sorted(out)


def prune_empty(path):
    for r, ds, fs in os.walk(path, topdown=False):
        try:
            if not os.listdir(r):
                os.rmdir(r)
        except OSError:
            pass


def main():
    root = arg('--root', r'D:\资料库\01 教学资源')
    src = arg('--src', '专项突破')
    dst = arg('--dst', '专项训练')
    run = 'run' in sys.argv

    dirs = collect(root, src)
    plan, mapping = [], {}
    n_file = n_conflict = 0
    for s in dirs:
        t = os.path.join(os.path.dirname(s), dst)
        files = []
        for r, ds, fs in os.walk(s):
            for f in fs:
                files.append(os.path.join(r, f))
        n_file += len(files)
        if not os.path.exists(t):
            plan.append(('rename', s, t, files))
        else:
            plan.append(('merge', s, t, files))

    for kind, s, t, files in plan:
        for old in files:
            if kind == 'rename':
                mapping[old] = os.path.join(t, os.path.relpath(old, s))
            else:
                target = os.path.join(t, os.path.relpath(old, s))
                if os.path.exists(target):
                    base, ext = os.path.splitext(target)
                    target = base + '_' + src + ext
                    n = 2
                    while os.path.exists(target):
                        target = '%s_%s%d%s' % (base, src, n, ext); n += 1
                    n_conflict += 1
                mapping[old] = target

    print('%s：%s 目录 %d 个、文件 %d 个（整目录改名 %d、逐文件移入 %d）' % (
        '已执行' if run else 'dry', src, len(dirs), n_file,
        sum(1 for p in plan if p[0] == 'rename'), sum(1 for p in plan if p[0] == 'merge')))
    print('  同名文件改名保留 %d 个' % n_conflict)

    if run:
        for kind, s, t, files in plan:
            if kind == 'rename':
                os.rename(s, t)
            else:
                for old in files:
                    target = mapping[old]
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    shutil.move(old, target)
                prune_empty(s)
        print('  完成')
    out = os.path.join(MAP_DIR, '_merge_%s_to_%s.json' % (src, dst))
    json.dump(mapping, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('  映射 -> %s' % out)


if __name__ == '__main__':
    main()
