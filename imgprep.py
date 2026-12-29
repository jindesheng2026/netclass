# -*- coding: utf-8 -*-
"""图片预处理：WMF/EMF 高倍渲染为 PNG，过小的位图放大，保证题图清晰

两级加速：
1) 内容哈希缓存（data/imgcache）：同一张公式图在全库重复出现，只渲染一次
2) 批量并行渲染（pwsh -Parallel）：每批 8 线程
"""
import os
import hashlib
import shutil
import subprocess

MIN_SIDE = 200
SCALE_SMALL = 3
CAP = 720
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'imgcache')

PS = r'''
$dir = "%s"
$t0 = Get-Date
$files = Get-ChildItem -LiteralPath $dir -Include *.wmf,*.emf -Recurse -ErrorAction SilentlyContinue |
         Where-Object { $_.Name -notlike "*_new*" }
$files | ForEach-Object -Parallel {
  Add-Type -AssemblyName System.Drawing
  try{
    $img=[System.Drawing.Image]::FromFile($_.FullName)
    $w=[int]$img.Width; $h=[int]$img.Height
    if($w -le 0 -or $h -le 0){ $img.Dispose(); return }
    $scale = 3
    if([Math]::Max($w,$h) -lt 120){ $scale = 5 }
    elseif([Math]::Max($w,$h) -lt 200){ $scale = 4 }
    $bmp = New-Object System.Drawing.Bitmap([int]($w*$scale),[int]($h*$scale))
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::White)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.DrawImage($img,0,0,$bmp.Width,$bmp.Height)
    $bmp.Save((Join-Path $_.DirectoryName ($_.BaseName + ".png")),[System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose(); $img.Dispose()
  }catch{}
} -ThrottleLimit 8
'''


def _md5(path):
    h = hashlib.md5()
    try:
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                h.update(chunk)
    except Exception:
        return None
    return h.hexdigest()


def convert_vector(media_dir, only=None):
    """WMF/EMF -> 3~5 倍 PNG；命中等价缓存直接拷，未命中的并行渲染"""
    if not os.path.isdir(media_dir):
        return 0
    os.makedirs(CACHE, exist_ok=True)
    names = [f for f in os.listdir(media_dir) if f.lower().endswith(('.wmf', '.emf'))]
    if only is not None:
        keep = set(only)
        names = [f for f in names if f in keep]
    if not names:
        return 0
    todo = []
    hit = 0
    for fn in names:
        src = os.path.join(media_dir, fn)
        dst = os.path.splitext(src)[0] + '.png'
        if os.path.exists(dst) and os.path.getsize(dst) > 0:
            continue
        key = _md5(src)
        cpath = os.path.join(CACHE, (key or '') + '.png') if key else None
        if cpath and os.path.exists(cpath):
            try:
                shutil.copyfile(cpath, dst)
                hit += 1
                continue
            except Exception:
                pass
        todo.append(src)
    if todo:
        exe = 'pwsh' if shutil.which('pwsh') else 'powershell'
        try:
            subprocess.run([exe, '-NoProfile', '-NonInteractive', '-Command', PS % media_dir.replace('\\', '\\\\')],
                           capture_output=True, timeout=900)
        except Exception:
            pass
        # 渲染成功的写进缓存，供全库复用
        for src in todo:
            dst = os.path.splitext(src)[0] + '.png'
            if os.path.exists(dst) and os.path.getsize(dst) > 0:
                key = _md5(src)
                if key:
                    try:
                        shutil.copyfile(dst, os.path.join(CACHE, key + '.png'))
                    except Exception:
                        pass
    return len(names)


def upscale_small(media_dir, min_side=MIN_SIDE, cap=CAP, only=None):
    """小位图放大，避免显示时糊成一团"""
    try:
        from PIL import Image
    except Exception:
        return 0
    n = 0
    keep = set(only) if only is not None else None
    for fn in os.listdir(media_dir):
        ext = os.path.splitext(fn)[1].lower()
        if ext not in ('.png', '.jpg', '.jpeg', '.bmp', '.gif'):
            continue
        if keep is not None and fn not in keep:
            continue
        fp = os.path.join(media_dir, fn)
        try:
            with Image.open(fp) as im:
                w, h = im.size
                long_side = max(w, h)
                if long_side >= min_side:
                    continue
                k = SCALE_SMALL
                if long_side * k > cap:
                    k = max(1.0, cap / float(long_side))
                if k <= 1.05:
                    continue
                nw, nh = int(w * k), int(h * k)
                im2 = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
                im3 = im2.resize((nw, nh), Image.LANCZOS)
                save_ext = '.png' if im.mode in ('RGBA', 'LA', 'P') else ext
                out = os.path.splitext(fp)[0] + save_ext
                im3.save(out)
                if out != fp and os.path.exists(fp):
                    try:
                        os.remove(fp)
                    except Exception:
                        pass
                n += 1
        except Exception:
            continue
    return n


def process(media_dir, only=None):
    a = convert_vector(media_dir, only=only)
    only_png = None
    if only is not None:
        only_png = set()
        for f in only:
            base, ext = os.path.splitext(f)
            if ext.lower() in ('.wmf', '.emf'):
                only_png.add(base + '.png')
            else:
                only_png.add(f)
    b = upscale_small(media_dir, only=only_png)
    return {'vector': a, 'upscaled': b}
