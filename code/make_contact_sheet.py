"""Tao contact_sheet.jpg: moi hang 1 clip, 10 thumbnail (frame 1,3,5,...,19), co nhan clip + loai canh.

Chay:  python code/make_contact_sheet.py [thu_muc_team] [so_cot]
Can:   pip install pillow
"""
import csv, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
COLS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
TW, TH, LABEL_W = 256, 144, 170

scene = {r["clip_id"]: (r.get("scene", ""), r.get("conditions", ""), r.get("overlap", ""))
         for r in csv.DictReader(open(root / "sources.csv", encoding="utf-8-sig"))}
clips = sorted(d for d in (root / "frames").iterdir() if d.is_dir())

sheet = Image.new("RGB", (LABEL_W + COLS * TW, len(clips) * TH), "white")
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("arial.ttf", 18)
    small = ImageFont.truetype("arial.ttf", 13)
except OSError:
    font = small = ImageFont.load_default()

for row, d in enumerate(clips):
    files = sorted(d.glob("*.jpg"))
    step = max(1, len(files) // COLS)
    picks = files[::step][:COLS]
    y = row * TH
    sc, cond, ov = scene.get(d.name, ("", "", ""))
    draw.text((8, y + 10), d.name + ("  [OVERLAP]" if ov == "yes" else ""), fill="black", font=font)
    for i, line in enumerate(sc.split(";") + [cond]):
        draw.text((8, y + 40 + i * 18), line, fill="dimgray", font=small)
    for col, f in enumerate(picks):
        with Image.open(f) as im:
            sheet.paste(im.convert("RGB").resize((TW, TH)), (LABEL_W + col * TW, y))
        draw.text((LABEL_W + col * TW + 4, y + 2), f.stem[-3:], fill="yellow", font=small)
    draw.line([(0, y + TH - 1), (sheet.width, y + TH - 1)], fill="black", width=2)

out = root / "contact_sheet.jpg"
sheet.save(out, quality=85)
print(f"Da luu {out}  ({sheet.width}x{sheet.height}, {len(clips)} clip)")
