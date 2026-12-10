"""Crea le versioni leggere di ogni foto (per siti e gestionale).

Per ogni foto CODICE/nome.jpg crea:
  CODICE/mini/nome.webp   lato lungo 360 px  (miniature)
  CODICE/media/nome.webp  lato lungo 960 px  (copertine)
Le foto originali non vengono toccate. Le versioni di foto cancellate vengono rimosse.
"""
import os, sys
from PIL import Image, ImageOps

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
SOLO_MANCANTI = "--solo-mancanti" in sys.argv
EXT = (".jpg", ".jpeg", ".png", ".webp")
SIZES = {"mini": (360, 70), "media": (960, 74)}
made = removed = 0
for code in sorted(os.listdir(ROOT)):
    d = os.path.join(ROOT, code)
    if code.startswith(".") or not os.path.isdir(d):
        continue
    stems = set()
    for f in sorted(os.listdir(d)):
        src = os.path.join(d, f)
        stem, ext = os.path.splitext(f)
        if not os.path.isfile(src) or ext.lower() not in EXT:
            continue
        stems.add(stem)
        for sub, (side, q) in SIZES.items():
            out = os.path.join(d, sub, stem + ".webp")
            if os.path.exists(out) and (SOLO_MANCANTI or os.path.getmtime(out) >= os.path.getmtime(src)):
                continue
            try:
                with Image.open(src) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((side, side), Image.LANCZOS)
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    im.save(out, "WEBP", quality=q, method=6)
                    made += 1
            except Exception as e:
                print("ERRORE", src, e)
    for sub in SIZES:
        sd = os.path.join(d, sub)
        if os.path.isdir(sd):
            for f in os.listdir(sd):
                if os.path.splitext(f)[0] not in stems:
                    os.remove(os.path.join(sd, f)); removed += 1
print(f"create {made}, rimosse {removed}")
