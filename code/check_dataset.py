"""Kiem quy cach du lieu (QCD-25, QCD-27) + do phu loai canh.

Chay:  python code/check_dataset.py [thu_muc_team]   (mac dinh: thu muc cha cua code/)
Can:   pip install pillow
"""
import csv, hashlib, re, sys
from pathlib import Path
from PIL import Image

TEAM = "teamA"
N_FRAMES, WIDTH = 20, 1280
REQ_COLS = ["clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent",
            "recorded_date", "location", "start_time", "scene", "conditions", "overlap", "note"]
MUST_FILL = ["source_type", "url_or_owner", "licence_or_consent", "start_time", "scene", "conditions"]
SCENES = {"giao_lo_den": "Giao lo co den", "vach_ro": "Duong vach ro",
          "hem_vach_mo": "Hem / vach mo", "nhieu_bien": "Nhieu bien"}

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
errors, warns = [], []

# ---- QCD-27: frame ----
pat = re.compile(rf"^{TEAM}_(c\d\d)_(\d{{3}})\.jpg$")
all_hash = {}
clip_dirs = sorted(d for d in (root / "frames").iterdir() if d.is_dir())
print(f"{'clip':5} {'so frame':>8} {'kich thuoc':>11}  trang thai")
for d in clip_dirs:
    files = sorted(d.glob("*.jpg"))
    msgs = []
    if len(files) != N_FRAMES:
        msgs.append(f"co {len(files)} frame (can {N_FRAMES})")
    bad = [f.name for f in files if not (m := pat.match(f.name)) or m.group(1) != d.name]
    if bad:
        msgs.append(f"sai ten mau: {bad[0]}" + (f" (+{len(bad)-1})" if len(bad) > 1 else ""))
    nums = sorted(int(m.group(2)) for f in files if (m := pat.match(f.name)))
    if nums and nums != list(range(1, len(nums) + 1)):
        msgs.append("so thu tu khong lien mach")
    sizes = set()
    for f in files:
        with Image.open(f) as im:
            sizes.add(im.size)
        h = hashlib.md5(f.read_bytes()).hexdigest()
        if h in all_hash:
            msgs.append(f"frame trung: {f.name} = {all_hash[h]}")
        all_hash[h] = f.name
    if any(w != WIDTH for w, _ in sizes):
        msgs.append(f"rong khac {WIDTH}px: {sizes}")
    size_txt = "x".join(map(str, next(iter(sizes)))) if len(sizes) == 1 else ("-" if not sizes else "nhieu")
    print(f"{d.name:5} {len(files):>8} {size_txt:>11}  {'OK' if not msgs else 'LOI: ' + '; '.join(msgs)}")
    errors += [f"[QCD-27] {d.name}: {m}" for m in msgs]

# ---- QCD-25: sources.csv ----
rows = list(csv.DictReader(open(root / "sources.csv", encoding="utf-8-sig")))
missing_cols = [c for c in REQ_COLS if c not in (rows[0].keys() if rows else [])]
if missing_cols:
    errors.append(f"[QCD-25] sources.csv thieu cot: {missing_cols}")
for r in rows:
    empty = [c for c in MUST_FILL if not (r.get(c) or "").strip()]
    if "XÁC NHẬN" in (r.get("licence_or_consent") or "").upper():
        empty.append("licence_or_consent (chua xac nhan)")
    if empty:
        warns.append(f"[QCD-25] {r['clip_id']}: con trong {', '.join(empty)}")

# ---- loai canh & overlap ----
print("\nDo phu loai canh (can >= 2 moi loai):")
for key, name in SCENES.items():
    clips = [r["clip_id"] for r in rows if key in (r.get("scene") or "").split(";")]
    print(f"  {name:16} {len(clips)}  {', '.join(clips)}  {'OK' if len(clips) >= 2 else 'THIEU'}")
    if len(clips) < 2:
        errors.append(f"[canh] {name}: moi co {len(clips)} clip")
night = [r["clip_id"] for r in rows if (r.get("conditions") or "") in ("dem", "mua")]
print(f"  Dem / mua (nen co) {len(night)}  {', '.join(night)}")
ov = [r["clip_id"] for r in rows if (r.get("overlap") or "").strip() == "yes"]
print(f"  Overlap clip       {len(ov)}  {', '.join(ov)}  {'OK' if len(ov) == 2 else 'CAN DUNG 2'}")

ok_clips = sum(1 for d in clip_dirs if len(list(d.glob('*.jpg'))) == N_FRAMES)
print(f"\nTong: {ok_clips} clip du {N_FRAMES} frame / {len(clip_dirs)} thu muc")
print("\n".join(["\nLOI:"] + errors) if errors else "\nKhong co loi quy cach.")
print("\n".join(["\nCAN BO SUNG:"] + warns) if warns else "")
