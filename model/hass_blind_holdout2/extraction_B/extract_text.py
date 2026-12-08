import sys, pypdf
r = pypdf.PdfReader(sys.argv[1])
out = sys.argv[2]
with open(out, "w", encoding="utf-8") as f:
    for i, p in enumerate(r.pages):
        f.write(f"\n===== PAGE {i+1} =====\n")
        f.write(p.extract_text() or "")
        try:
            imgs = list(p.images)
        except Exception as e:
            imgs = []
        for j, im in enumerate(imgs):
            name = f"{sys.argv[3]}/p{i+1:03d}_{j}_{im.name}"
            with open(name, "wb") as g:
                g.write(im.data)
            f.write(f"\n[IMAGE {name}]\n")
print(len(r.pages))
