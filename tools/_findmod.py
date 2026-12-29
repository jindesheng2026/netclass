import glob, os
for p in glob.glob(r"E:\jin\netclass\**\pdfimg.py", recursive=True):
    print(p, os.path.getsize(p))
