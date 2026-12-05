"""Lay mau nhan de kiem QC (Phieu QC 2) va tu kiem cac loi may kiem duoc.
Reviewer xem lai tung dong tren CVAT, sua cot qc_code / severity / description neu can.

    python code/qc_sample.py --per-file 8 --seed 20 > qc2_sheet.csv

Tu kiem:
- QCV-21 (ID, chinh): track biển / đèn / vạch song <= 2 frame -> nghi mot vat bi tach nhieu ID.
- QCV-22 (thuoc tinh, chinh): flicker A -> B -> A trong <= 2 frame.
- QCV-23 (hinh ve, nhe): khung / vach nhay > 30 px giua 2 frame lien nhau.
- Thuoc tinh 'unknown' (guideline v1 quy tac 9): ghi chu, reviewer quyet dinh.
"""
import argparse, csv, random, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
_argv, sys.argv = sys.argv, ["x", "--clip", "x"]
import iaa
sys.argv = _argv

ap = argparse.ArgumentParser()
ap.add_argument("--files", nargs="*", default=["c01_v1", "c02_gold", "c03_v1", "c05_gold", "c07", "c08", "c09", "c10"])
ap.add_argument("--per-file", type=int, default=8)
ap.add_argument("--seed", type=int, default=20)
ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
a = ap.parse_args()
rng = random.Random(a.seed)

w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(["sample_id", "clip_id", "frame", "track_id", "class", "qc_code", "severity", "description", "reviewer"])
n = 0
for name in a.files:
    data, size = iaa.load(Path(a.root) / "cvat_export" / f"teamA_{name}.xml")
    items = [(k, f) for k, t in data.items() for f in t["frames"]]
    rng.shuffle(items)
    seen, pick = set(), []
    for k, f in items:                    # moi track toi da 1 mau truoc, roi moi lay them
        if k not in seen:
            seen.add(k); pick.append((k, f))
    pick += [x for x in items if x not in pick]
    for k, f in pick[: a.per_file]:
        t = data[k]; lab = t["label"]; fr = sorted(t["frames"])
        issues = []
        if lab != "drivable" and len(fr) <= 2:
            issues.append(("QCV-21", "chính", f"track chỉ sống {len(fr)} frame: kiểm xem có bị tách ID"))
        key = iaa.ATTR.get(lab)
        if key:
            vals = [t["frames"][x][1].get(key) for x in fr]
            for i in range(len(vals) - 2):
                if vals[i] != vals[i + 1] and vals[i] in vals[i + 2:i + 3]:
                    issues.append(("QCV-22", "chính", f"{key} đổi {vals[i]}→{vals[i+1]}→{vals[i]} quanh frame {fr[i+1]+1:03d}"))
                    break
            v = t["frames"][f][1].get(key)
            if v == "unknown":
                issues.append(("", "", f"{key} = unknown: điền nếu nhìn rõ (v1 quy tắc 9)"))
        jumps = []
        for x, y in zip(fr, fr[1:]):
            if y == x + 1:
                g1, g2 = t["frames"][x][0], t["frames"][y][0]
                c1 = g1.reshape(-1, 2).mean(0) if t["kind"] != "box" else np.array([(g1[0] + g1[2]) / 2, (g1[1] + g1[3]) / 2])
                c2 = g2.reshape(-1, 2).mean(0) if t["kind"] != "box" else np.array([(g2[0] + g2[2]) / 2, (g2[1] + g2[3]) / 2])
                if t["kind"] == "box" or g1.shape == g2.shape:
                    jumps.append((float(np.linalg.norm(c2 - c1)), y))
        big = [j for j in jumps if j[0] > 30]
        if big:
            issues.append(("QCV-23", "nhẹ", f"tâm nhảy {big[0][0]:.0f} px ở frame {big[0][1]+1:03d}"))
        if not issues:
            issues = [("OK", "", "")]
        clip = name.split("_")[0]
        for code, sev, desc in issues:
            n += 1
            w.writerow([f"S{n:03d}", clip, f"f{f+1:03d}", k, lab, code, sev, desc, "auto; Trinh duyệt"])
