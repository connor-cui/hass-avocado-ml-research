import sys, os, pypdf
r = pypdf.PdfReader(sys.argv[1]); outdir = sys.argv[2]
for i, p in enumerate(r.pages):
    try:
        imgs = list(p.images)
    except Exception as e:
        print(i+1, "ERR", e); continue
    for j, im in enumerate(imgs):
        ext = os.path.splitext(im.name)[1] or ".png"
        fn = os.path.join(outdir, f"p{i+1:02d}_img{j}{ext}")
        open(fn, "wb").write(im.data)
        print(i+1, fn, len(im.data))
