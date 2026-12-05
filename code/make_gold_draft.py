"""Ghep ban NHAP team-gold tu cac file nguoi gan (CVAT for video 1.1), theo guideline v1.
Reviewer nhap file nhap vao CVAT, duyet tung cho trong danh sach, sua, roi export thanh teamA_<clip>_gold.xml.

    python code/make_gold_draft.py --clip c02 --drivable ann1 --lane ann3 --out ../gold_draft

Quy tac ghep:
- drivable: lay nguyen cua nguoi --drivable (quy tac 6: ca mat duong).
- lane: lay nguyen cua nguoi --lane (quy tac 7: mot vach dut = mot track).
- traffic_sign / traffic_light: ghep track giua cac nguoi (IoU khung >= 0.5 o >= nua so frame chung).
  Track khop: frame co ca hai -> trung binh khung; thuoc tinh lay gia tri khac "unknown"; hai gia tri khac nhau -> ghi CAN DUYET.
  Track chi mot nguoi gan -> van giu, ghi CAN DUYET.
- road_arrow: chi giu khi ca hai nguoi cung gan (khop polygon); con lai ghi CAN DUYET.
"""
import argparse, itertools, sys
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
_argv, sys.argv = sys.argv, ["x", "--clip", "x"]
import iaa  # dung lai ham doc + noi suy + IoU
sys.argv = _argv

ap = argparse.ArgumentParser()
ap.add_argument("--clip", required=True)
ap.add_argument("--anns", nargs="*", default=None, help="mac dinh: moi file cvat_export/teamA_<clip>_ann*.xml")
ap.add_argument("--drivable", default="ann1")
ap.add_argument("--lane", default="ann3")
ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
ap.add_argument("--out", required=True)
ap.add_argument("--min-votes", type=int, default=1, help="giu vat khi >= so nguoi nay cung gan (ban chot: 2)")
ap.add_argument("--name", default="gold_draft")
a = ap.parse_args()

root = Path(a.root)
files = sorted((root / "cvat_export").glob(f"teamA_{a.clip}_ann[0-9].xml")) if not a.anns else [Path(f) for f in a.anns]
data, size = {}, 20
for f in files:
    name = f.stem.split("_")[-1]
    data[name], s = iaa.load(f); size = max(size, s)
print("nguoi gan:", list(data))

notes = []          # (frame dau, frame cuoi, lop, mo ta)
gold = []           # (label, kind, {frame: (geom, attrs)})


def tracks(n, lab):
    return [(k, t) for k, t in data[n].items() if t["label"] == lab]


# drivable, lane: lay nguyen
for lab, who in (("drivable", a.drivable), ("lane", a.lane)):
    for k, t in tracks(who, lab):
        gold.append((lab, t["kind"], t["frames"]))
    others = [n for n in data if n != who]
    notes.append((0, size - 1, lab, f"lay theo {who} ({len(tracks(who, lab))} track); "
                  + ", ".join(f"{n} co {len(tracks(n, lab))} track" for n in others) + ". Kiem lai theo quy tac v1."))


def sim(t1, t2, kind):
    common = set(t1["frames"]) & set(t2["frames"])
    if not common:
        return 0.0
    ok = 0
    for f in common:
        g1, g2 = t1["frames"][f][0], t2["frames"][f][0]
        v = iaa.iou_box(g1, g2) if kind == "box" else iaa.iou_mask(iaa.raster(g1, kind), iaa.raster(g2, kind))
        ok += v >= 0.5
    return ok / len(common)


def merge_attr(vals):
    from collections import Counter
    real = Counter(v for v in vals if v and v != "unknown")
    if not real:
        return "unknown", False
    top = real.most_common()
    return top[0][0], len(top) > 1


for lab in ("traffic_sign", "traffic_light", "road_arrow"):
    names = list(data)
    groups = [[(n, k)] for n in names[:1] for k, _ in tracks(n, lab)]
    for n in names[1:]:
        for k, t in tracks(n, lab):
            best, bs = None, 0.0
            for g in groups:
                if any(m == n and set(data[m][kk]["frames"]) & set(t["frames"]) for m, kk in g):
                    continue
                s = max(sim(data[m][kk], t, t["kind"]) for m, kk in g)
                if s > bs:
                    best, bs = g, s
            if best is not None and bs >= 0.5:
                best.append((n, k))
            else:
                groups.append([(n, k)])
    for g in groups:
        ts = [data[m][k] for m, k in g]
        kind = ts[0]["kind"]
        who = "+".join(sorted({m for m, _ in g}))
        frs = sorted(set().union(*[t["frames"] for t in ts]))
        votes = len({m for m, _ in g})
        if votes < a.min_votes:
            notes.append((frs[0], frs[-1], lab, f"chi {who} gan (track {g[0][1]}): BO (duoi {a.min_votes} nguoi)"))
            continue
        if lab == "road_arrow" and votes < len(data) and a.min_votes <= 1:
            notes.append((frs[0], frs[-1], lab, f"chi {who} gan (track {g[0][1]}): BO khoi ban nhap; them lai neu dung la mu ten son (quy tac 11)"))
            continue
        out, conflict = {}, set()
        for f in frs:
            have = [t["frames"][f] for t in ts if f in t["frames"]]
            geom = np.mean([h[0] for h in have], axis=0) if kind == "box" else have[0][0]
            attrs = {}
            for key in set().union(*[h[1] for h in have]):
                v, c = merge_attr([h[1].get(key) for h in have])
                attrs[key] = v
                if c:
                    conflict.add(f"{key}: " + " / ".join(sorted({h[1].get(key) for h in have})))
            out[f] = (geom, attrs)
        gold.append((lab, kind, out))
        if votes < len(data) and a.min_votes <= 1:
            notes.append((frs[0], frs[-1], lab, f"chi {who} gan (track {g[0][1]}): giu hay xoa?"))
        if conflict:
            notes.append((frs[0], frs[-1], lab, f"{who} khac thuoc tinh: " + "; ".join(sorted(conflict))))
        unk = [f for f, (_, at) in out.items() if "unknown" in at.values()]
        if unk:
            notes.append((unk[0], unk[-1], lab, f"{who}: con 'unknown' o {len(unk)} frame, dien neu nhin ro (quy tac 9)"))

# ---------- ghi XML ----------
xr = ET.Element("annotations")
ET.SubElement(xr, "version").text = "1.1"
mt = ET.SubElement(ET.SubElement(xr, "meta"), "task")
ET.SubElement(mt, "name").text = f"teamA_{a.clip}_{a.name}"
ET.SubElement(mt, "size").text = str(size)
for tid, (lab, kind, frames) in enumerate(gold):
    tr = ET.SubElement(xr, "track", id=str(tid), label=lab, source="manual")
    fs = sorted(frames)
    for i, f in enumerate(fs):
        geom, attrs = frames[f]
        el = {"frame": str(f), "keyframe": "1", "outside": "0", "occluded": "0", "z_order": "0"}
        if kind == "box":
            el.update(dict(zip(("xtl", "ytl", "xbr", "ybr"), (f"{v:.2f}" for v in geom))))
        else:
            el["points"] = ";".join(f"{x:.2f},{y:.2f}" for x, y in geom)
        s = ET.SubElement(tr, kind, el)
        for k2, v in attrs.items():
            ET.SubElement(s, "attribute", name=k2).text = v
        nxt = f + 1
        if nxt < size and (i + 1 == len(fs) or fs[i + 1] != nxt):
            e2 = dict(el, frame=str(nxt), outside="1")
            s2 = ET.SubElement(tr, kind, e2)
            for k2, v in attrs.items():
                ET.SubElement(s2, "attribute", name=k2).text = v
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
ET.indent(xr)
ET.ElementTree(xr).write(out / f"teamA_{a.clip}_{a.name}.xml", encoding="utf-8", xml_declaration=True)

lines = [f"## {a.clip}: cho can Reviewer duyet ({len(notes)})", "",
         f"File: `teamA_{a.clip}_{a.name}.xml` ({len(gold)} track). Nguoi gan: {', '.join(data)}.", "",
         "| # | Frame | Lop | Can xem | Quyet dinh |", "|---|---|---|---|---|"]
for i, (f0, f1, lab, txt) in enumerate(sorted(notes, key=lambda x: (x[2], x[0])), 1):
    lines.append(f"| {i} | f{f0:02d}–f{f1:02d} | {lab} | {txt} | |")
(out / f"duyet_{a.clip}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
