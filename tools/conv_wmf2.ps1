Add-Type -AssemblyName System.Drawing
$code = @"
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;

public static class WmfCvt2 {
    public static string Run(string listPath, double scale, int maxW) {
        int ok = 0, bad = 0, skip = 0;
        foreach (var line in File.ReadLines(listPath)) {
            var p = line.Trim();
            if (p.Length == 0) continue;
            var dir = Path.GetDirectoryName(p);
            var name = Path.GetFileNameWithoutExtension(p);
            var outPath = Path.Combine(dir, name + ".png");
            if (File.Exists(outPath)) { skip++; continue; }
            try {
                using (var img = Image.FromFile(p)) {
                    double s = scale;
                    if (img.Width * s > maxW) s = (double)maxW / img.Width;
                    int w = Math.Max(1, (int)(img.Width * s));
                    int h = Math.Max(1, (int)(img.Height * s));
                    using (var bmp = new Bitmap(w, h)) {
                        using (var g = Graphics.FromImage(bmp)) {
                            g.Clear(Color.White);
                            g.SmoothingMode = SmoothingMode.HighQuality;
                            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                            g.DrawImage(img, new Rectangle(0, 0, w, h));
                        }
                        bmp.Save(outPath, ImageFormat.Png);
                    }
                }
                ok++;
            } catch (Exception) { bad++; }
        }
        return "ok=" + ok + " skip=" + skip + " bad=" + bad;
    }
}
"@
Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing
$t0 = Get-Date
$r = [WmfCvt2]::Run("E:\jin\netclass\data\export\_wmf_list2.txt", 0.5, 1600)
$r
"elapsed " + [int]((Get-Date)-$t0).TotalSeconds + "s"
