"""Do dong thuan (IAA) giua cac nguoi gan nhan tren overlap clip, tu file CVAT for video 1.1.

Chay:
    python code/iaa.py --clip c02 --tag v0
    python code/iaa.py --clip c02 --files cvat_export/teamA_c02_ann1.xml cvat_export/teamA_c02_ann2.xml
    python code/iaa.py --clip c02 --gold cvat_export/teamA_c02_gold.xml     # so tung nguoi voi team-gold (Task 6)
Ket qua: in bang + ghi them vao iaa_<tag>.md

Cach tinh (de giai thich khi coach hoi):
1. Doc moi track, noi suy tuyen tinh giua cac keyframe -> hinh cua moi vat o moi frame (bo frame outside).
2. Ghep cap theo tung frame, tung lop: tinh do giong cho moi cap (box: IoU khung; polygon: IoU vung to;
   lane: IoU cua 2 duong ve day 20 px), ghep tham lam tu cao xuong, chi nhan cap >= 0.5.
3. F1 = 2PR/(P+R); P = so cap ghep / so hinh cua nguoi A; R = so cap ghep / so hinh cua nguoi B.
4. Do lech vach = khoang cach trung binh (px) tu cac diem tren vach A toi vach B (lay 2 chieu), tren cac cap lane da ghep.
5. Kappa = (Po - Pe)/(1 - Pe) tren thuoc tinh cua cac cap da ghep (Po: ti le giong; Pe: giong do ngau nhien).
6. ID switch: voi moi track cua A, xem no duoc ghep voi track nao cua B qua cac frame; moi lan doi sang track khac = 1.
7. Flicker (moi nguoi, moi track): thuoc tinh doi o frame t roi quay lai gia tri cu trong <= 2 frame (A->B->A).
"""
import argparse, glob, itertools, re
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np, cv2

W, H = 1280, 720
ATTR = {"traffic_light": "color", "traffic_sign": "sign_group", "lane": "type", "road_arrow": "direction"}
LANE_EXTRA = "color"


# ---------- doc + noi suy ----------
def load(path):
    """-> {track_key: {"label", "kind", "frames": {f: (geom, attrs)}}}"""
    root = ET.parse(path).getroot()
    size = int(root.findtext("meta/task/size") or root.findtext("meta/job/size") or 0)
    out = {}
    for t in root.findall("track"):
        shapes = sorted([s for s in t if s.tag in ("box", "polygon", "polyline")], key=lambda s: int(s.get("frame")))
        if not shapes:
            continue
        kind = shapes[0].tag
        keys = []
        for s in shapes:
            if kind == "box":
                g = np.array([float(s.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")])
            else:
                g = np.array([[float(v) for v in p.split(",")] for p in s.get("points").split(";")])
            attrs = {a.get("name"): (a.text or "") for a in s.findall("attribute")}
            attrs.update({a.get("name"): (a.text or "") for a in t.findall("attribute")})
            keys.append((int(s.get("frame")), s.get("outside") == "1", g, attrs))
        frames = {}
        last_f = max(size - 1, keys[-1][0])
        for i, (f, outside, g, attrs) in enumerate(keys):
            if outside:
                continue
            nxt = keys[i + 1] if i + 1 < len(keys) else None
            end = nxt[0] if nxt else last_f + 1
            for fr in range(f, end):
                if nxt and not nxt[1] and (g.shape == nxt[2].shape):
                    a = (fr - f) / (nxt[0] - f)
                    frames[fr] = ((1 - a) * g + a * nxt[2], attrs)      # thuoc tinh giu tu keyframe truoc
                else:
                    frames[fr] = (g, attrs)
        out[t.get("id")] = {"label": t.get("label"), "kind": kind, "frames": frames}
    return out, size


# ---------- do giong ----------
def iou_box(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9)


def raster(g, kind):
    m = np.zeros((H, W), np.uint8)
    p = np.round(g).astype(np.int32).reshape(-1, 1, 2)
    if kind == "polygon":
        cv2.fillPoly(m, [p], 1)
    else:
        cv2.polylines(m, [p], False, 1, thickness=20)
    return m


def iou_mask(a, b):
    inter = np.logical_and(a, b).sum(); uni = np.logical_or(a, b).sum()
    return inter / uni if uni else 0.0


def sample(poly, n=50):
    seg = np.diff(poly, axis=0); L = np.r_[0, np.cumsum(np.hypot(*seg.T))]
    if L[-1] == 0:
        return poly[:1]
    t = np.linspace(0, L[-1], n)
    return np.c_[np.interp(t, L, poly[:, 0]), np.interp(t, L, poly[:, 1])]


def lane_dev(a, b):
    pa, pb = sample(a), sample(b)
    d = np.hypot(pa[:, None, 0] - pb[None, :, 0], pa[:, None, 1] - pb[None, :, 1])
    return (d.min(1).mean() + d.min(0).mean()) / 2


def match(items_a, items_b, kind):
    """items: [(track_id, geom, attrs)] cung 1 frame, 1 lop -> [(ia, ib, sim)] ghep tham lam sim >= 0.5"""
    if not items_a or not items_b:
        return []
    if kind == "box":
        S = [[iou_box(a[1], b[1]) for b in items_b] for a in items_a]
    else:
        ra = [raster(a[1], kind) for a in items_a]; rb = [raster(b[1], kind) for b in items_b]
        S = [[iou_mask(x, y) for y in rb] for x in ra]
    cand = sorted(((S[i][j], i, j) for i in range(len(items_a)) for j in range(len(items_b))), reverse=True)
    ua, ub, res = set(), set(), []
    for s, i, j in cand:
        if s < 0.5:
            break
        if i in ua or j in ub:
            continue
        ua.add(i); ub.add(j); res.append((i, j, s))
    return res


def kappa(pairs):
    if not pairs:
        return None
    cats = sorted({x for p in pairs for x in p}); n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def flicker(tracks, size):
    """dem A->B->A trong <= 2 frame, theo tung lop."""
    res = {}
    for t in tracks.values():
        name = ATTR.get(t["label"])
        if not name:
            continue
        seq = [t["frames"][f][1].get(name) for f in range(size) if f in t["frames"]]
        cnt = 0
        for i in range(1, len(seq)):
            if seq[i] != seq[i - 1]:
                back = seq[i + 1:i + 3]
                if seq[i - 1] in back:
                    cnt += 1
        res[t["label"]] = res.get(t["label"], 0) + cnt
    return res


# ---------- so 2 nguoi ----------
def compare(A, B, size):
    labels = sorted({t["label"] for t in A.values()} | {t["label"] for t in B.values()})
    stat = {}
    for lab in labels:
        ta = {k: t for k, t in A.items() if t["label"] == lab}
        tb = {k: t for k, t in B.items() if t["label"] == lab}
        kind = next(iter(ta.values() or tb.values()))["kind"]
        tp = na = nb = 0; devs = []; attr_pairs = []; extra_pairs = []; links = {}
        for f in range(size):
            ia = [(k, t["frames"][f][0], t["frames"][f][1]) for k, t in ta.items() if f in t["frames"]]
            ib = [(k, t["frames"][f][0], t["frames"][f][1]) for k, t in tb.items() if f in t["frames"]]
            na += len(ia); nb += len(ib)
            for i, j, s in match(ia, ib, kind):
                tp += 1
                if lab == "lane":
                    devs.append(lane_dev(ia[i][1], ib[j][1]))
                    extra_pairs.append((ia[i][2].get(LANE_EXTRA), ib[j][2].get(LANE_EXTRA)))
                if lab in ATTR:
                    attr_pairs.append((ia[i][2].get(ATTR[lab]), ib[j][2].get(ATTR[lab])))
                links.setdefault(ia[i][0], []).append(ib[j][0])
        P = tp / na if na else 0.0; R = tp / nb if nb else 0.0
        idsw = sum(sum(1 for x, y in zip(seq, seq[1:]) if x != y) for seq in links.values())
        stat[lab] = {"n_A": na, "n_B": nb, "TP": tp, "P": P, "R": R, "F1": 2 * P * R / (P + R) if P + R else 0.0,
                     "dev_px": float(np.mean(devs)) if devs else None, "kappa": kappa(attr_pairs),
                     "kappa_lane_color": kappa(extra_pairs) if lab == "lane" else None, "id_switch": idsw}
    return stat


def fmt(x, d=2):
    return "-" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True)
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--gold")
    ap.add_argument("--tag", default="v0")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--team", default="teamA")
    a = ap.parse_args()
    root = Path(a.root)
    files = a.files or sorted(glob.glob(str(root / "cvat_export" / f"{a.team}_{a.clip}_ann*.xml")))
    if len(files) < (1 if a.gold else 2):
        raise SystemExit(f"Can >= 2 file (hoac --gold). Tim thay: {files}")
    data = {}
    size = 0
    for f in files + ([a.gold] if a.gold else []):
        name = re.sub(r".*_(ann\d+|gold)\.xml$", r"\1", Path(f).name) if re.search(r"_(ann\d+|gold)\.xml$", f) else Path(f).stem
        data[name], s = load(f); size = max(size, s)
    pairs = [(n, "gold") for n in data if n != "gold"] if a.gold else list(itertools.combinations(data, 2))

    lines = [f"\n## {a.clip} · {a.tag} · " + ("so voi team-gold" if a.gold else "tung cap nguoi gan"), "",
             "| Cap | Lop | n_A | n_B | Khop | P | R | F1 | Lech vach (px) | Kappa | Kappa mau vach | ID switch |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    summary = {}
    for x, y in pairs:
        st = compare(data[x], data[y], size)
        for lab, s in st.items():
            lines.append(f"| {x}–{y} | {lab} | {s['n_A']} | {s['n_B']} | {s['TP']} | {fmt(s['P'])} | {fmt(s['R'])} | "
                         f"**{fmt(s['F1'])}** | {fmt(s['dev_px'], 1)} | {fmt(s['kappa'])} | {fmt(s['kappa_lane_color'])} | {s['id_switch']} |")
            summary.setdefault(lab, []).append(s)
    lines += ["", "**Trung binh cac cap:**", "", "| Lop | F1 | Lech vach (px) | Kappa | ID switch (tong) |", "|---|---|---|---|---|"]
    for lab, ss in summary.items():
        avg = lambda k: (lambda v: float(np.mean(v)) if v else None)([s[k] for s in ss if s[k] is not None])
        lines.append(f"| {lab} | **{fmt(avg('F1'))}** | {fmt(avg('dev_px'), 1)} | {fmt(avg('kappa'))} | {sum(s['id_switch'] for s in ss)} |")
    lines += ["", "**Flicker (moi nguoi):**", "", "| Nguoi | " + " | ".join(ATTR) + " |", "|---|" + "---|" * len(ATTR)]
    for n, d in data.items():
        fl = flicker(d, size)
        lines.append(f"| {n} | " + " | ".join(str(fl.get(l, 0)) for l in ATTR) + " |")
    text = "\n".join(lines)
    print(text)
    out = root / f"iaa_{a.tag}.md"
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(f"\n-> da ghi them vao {out}")


if __name__ == "__main__":
    main()
