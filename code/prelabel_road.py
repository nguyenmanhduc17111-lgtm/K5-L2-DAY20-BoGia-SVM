"""Pre-label drivable / lane / road_arrow / traffic_sign bang Mask2Former (Mapillary Vistas),
gop voi traffic_light tu YOLO -> 1 file CVAT for video 1.1 moi clip.

Chay (Kaggle, GPU T4):
    !pip install -q transformers opencv-python-headless
    !python prelabel_road.py --frames FRAMES --yolo_dir /kaggle/working/prelabel --out /kaggle/working/prelabel_full
Ket qua: teamA_cXX_prelabel_full.xml

Cach lam (de giai thich khi coach hoi):
- Mask2Former phan doan nghia tung pixel (65 lop Vistas). Lay cac lop: Road/Service Lane/Crosswalk/Lane Marking
  -> drivable; Lane Marking - General -> vach (lane) va mui ten (road_arrow); Traffic Sign (Front) -> bien.
- drivable: contour lon nhat cua mat duong -> polygon, chi o keyframe 0,5,10,15,19 (CVAT noi suy).
- lane: cac manh vach dai (ty le dai/rong >= 4) duoc gom thanh 1 vach neu thang hang (goc, giao diem day anh);
  >= 2 manh -> dashed, 1 manh -> solid; mau vang/trang theo HSV. Noi ID giua keyframe theo giao diem day anh.
- road_arrow: manh vach "tron" (ty le < 4, dien tich lon) o nua duoi anh -> polygon tai keyframe do.
- traffic_sign: vung bien -> khung chu nhat moi frame, noi ID theo IoU giua frame lien nhau.
- traffic_light: chep nguyen cac track den tu file YOLO (bo stop sign cua YOLO vi Vistas bat bien tot hon).
"""
import argparse, math
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np, cv2, torch
from PIL import Image
from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation

ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True)
ap.add_argument("--clips", nargs="*")
ap.add_argument("--team", default="teamA")
ap.add_argument("--yolo_dir", default=None, help="thu muc teamA_cXX_prelabel.xml cua YOLO (lay den)")
ap.add_argument("--out", default="/kaggle/working/prelabel_full")
ap.add_argument("--model", default="facebook/mask2former-swin-large-mapillary-vistas-semantic")
ap.add_argument("--vis", action="store_true", help="luu anh overlay de kiem tra")
args = ap.parse_args()

KF = [0, 5, 10, 15, 19]
dev = "cuda" if torch.cuda.is_available() else "cpu"
proc = AutoImageProcessor.from_pretrained(args.model)
model = Mask2FormerForUniversalSegmentation.from_pretrained(args.model).to(dev).eval()
L = {v: int(k) for k, v in model.config.id2label.items()}
ROAD = [L[n] for n in ("Road", "Service Lane", "Crosswalk - Plain", "Lane Marking - Crosswalk", "Lane Marking - General")]
MARK, SIGN = L["Lane Marking - General"], L["Traffic Sign (Front)"]


@torch.no_grad()
def segment(img):
    inp = proc(images=img, return_tensors="pt").to(dev)
    out = model(**inp)
    return proc.post_process_semantic_segmentation(out, target_sizes=[img.size[::-1]])[0].cpu().numpy()


def pts_str(pts):
    return ";".join(f"{x:.1f},{y:.1f}" for x, y in pts)


# ---------- drivable ----------
def drivable_poly(seg):
    m = np.isin(seg, ROAD).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return None
    c = max(cs, key=cv2.contourArea)
    if cv2.contourArea(c) < 0.01 * m.size:
        return None
    c = cv2.approxPolyDP(c, 0.004 * cv2.arcLength(c, True), True)
    return c[:, 0, :].astype(float).tolist()


# ---------- lane + arrow ----------
def lanes_arrows(seg, img_hsv):
    H, W = seg.shape
    m = (seg == MARK).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    pieces, arrows = [], []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < 25:
            continue
        ys, xs = np.nonzero(lab == i)
        (cx, cy), (rw, rh), _ = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
        elong = max(rw, rh) / max(1.0, min(rw, rh))
        if cy > 0.88 * H:            # day hinh: chu in / watermark (vung khong gan)
            continue
        if elong >= 4 and max(rw, rh) >= 8:
            vx, vy, x0, y0 = cv2.fitLine(np.column_stack([xs, ys]).astype(np.float32), cv2.DIST_L2, 0, 0.01, 0.01).ravel()
            if abs(vy) < 0.2:          # gan nam ngang -> khong phai vach doc (co the la vach dung)
                continue
            xb = x0 + (H - y0) * vx / vy
            ang = math.degrees(math.atan2(vx, vy)) % 180
            pieces.append({"xs": xs, "ys": ys, "xb": xb, "ang": ang, "len": max(rw, rh)})
        elif area >= 150 and cy > 0.5 * H:
            c, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            c = cv2.approxPolyDP(c[0], 2.0, True)
            if len(c) >= 3:
                arrows.append(c[:, 0, :].astype(float).tolist())
    groups = []
    for p in sorted(pieces, key=lambda p: -p["len"]):
        for g in groups:
            if abs(g["xb"] - p["xb"]) < 0.06 * W and min(abs(g["ang"] - p["ang"]), 180 - abs(g["ang"] - p["ang"])) < 12:
                g["ps"].append(p); break
        else:
            groups.append({"xb": p["xb"], "ang": p["ang"], "ps": [p]})
    lanes = []
    for g in groups:
        xs = np.concatenate([p["xs"] for p in g["ps"]]); ys = np.concatenate([p["ys"] for p in g["ps"]])
        y0, y1 = ys.min(), ys.max()
        if y1 - y0 < 40:
            continue
        deg = 2 if len(np.unique(ys)) > 30 else 1
        f = np.poly1d(np.polyfit(ys, xs, deg))
        yy = np.linspace(y0, y1, 5)
        hsv = img_hsv[ys, xs]
        yellow = np.mean((hsv[:, 0] > 12) & (hsv[:, 0] < 40) & (hsv[:, 1] > 80)) > 0.4
        lanes.append({"pts": [[float(f(y)), float(y)] for y in yy], "xb": float(f(H - 1)),
                      "type": "dashed" if len(g["ps"]) >= 2 else "solid", "color": "yellow" if yellow else "white"})
    return lanes, arrows


# ---------- sign ----------
def sign_boxes(seg):
    m = (seg == SIGN).astype(np.uint8)
    n, _, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    return [[x - 1, y - 1, x + w + 1, y + h + 1] for x, y, w, h, a in stats[1:] if a >= 60 and w >= 6 and h >= 6]


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9)


def link(dets_per_frame, score, thr, max_gap=2):
    """dets_per_frame: {frame: [obj]} -> list track {frame: obj}; noi greedy theo score >= thr."""
    tracks = []
    for fr in sorted(dets_per_frame):
        used = set()
        cands = [(score(t[max(t)], d), ti, di) for ti, t in enumerate(tracks) if 0 < fr - max(t) <= max_gap
                 for di, d in enumerate(dets_per_frame[fr])]
        for s, ti, di in sorted(cands, reverse=True):
            if s < thr or di in used or fr in tracks[ti]:
                continue
            tracks[ti][fr] = dets_per_frame[fr][di]; used.add(di)
        for di, d in enumerate(dets_per_frame[fr]):
            if di not in used:
                tracks.append({fr: d})
    return tracks


# ---------- XML ----------
def write_track(root, tid, label, kind, frames, n, next_kf, to_attrs, to_geom):
    tr = ET.SubElement(root, "track", id=str(tid), label=label, source="auto")
    frs = sorted(frames)
    for i, fr in enumerate(frs):
        for f_out, outside in ((fr, 0),) + (((next_kf(fr), 1),) if (i + 1 == len(frs) or frs[i + 1] != next_kf(fr)) and next_kf(fr) is not None else ()):
            el = ET.SubElement(tr, kind, frame=str(f_out), keyframe="1", outside=str(outside), occluded="0", z_order="0",
                               **to_geom(frames[fr]))
            for k, v in to_attrs(frames[fr]).items():
                ET.SubElement(el, "attribute", name=k).text = v


def run_clip(clip_dir, out_dir):
    files = sorted(clip_dir.glob("*.jpg")); n = len(files)
    nk = lambda fr: next((k for k in KF if k > fr), None)
    nf = lambda fr: fr + 1 if fr + 1 < n else None
    drv, lanes, arrows, signs = {}, {}, {}, {}
    for fr, f in enumerate(files):
        img = Image.open(f).convert("RGB")
        seg = segment(img)
        signs[fr] = sign_boxes(seg)
        if fr in KF:
            p = drivable_poly(seg)
            if p: drv[fr] = p
            ls, ars = lanes_arrows(seg, cv2.cvtColor(np.array(img), cv2.COLOR_RGB2HSV))
            lanes[fr], arrows[fr] = ls, ars
        if args.vis and fr == 10:
            vis = np.array(img).copy()
            col = {r: (0, 200, 255) for r in ROAD}; col[MARK] = (255, 0, 0); col[SIGN] = (255, 220, 0)
            for k, c in col.items():
                vis[seg == k] = (0.5 * vis[seg == k] + 0.5 * np.array(c)).astype(np.uint8)
            Image.fromarray(vis).save(out_dir / f"vis_{clip_dir.name}_f010.jpg")

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(ET.SubElement(root, "meta"), "task")
    ET.SubElement(meta, "size").text = str(n); ET.SubElement(meta, "mode").text = "interpolation"
    tid = 0; stat = {}

    if drv:
        write_track(root, tid, "drivable", "polygon", drv, n, nk, lambda o: {}, lambda o: {"points": pts_str(o)}); tid += 1
        stat["drivable"] = 1
    lane_tracks = link({k: v for k, v in lanes.items()}, lambda a, b: -abs(a["xb"] - b["xb"]), -120, max_gap=5)
    for t in lane_tracks:
        write_track(root, tid, "lane", "polyline", t, n, nk, lambda o: {"type": o["type"], "color": o["color"]},
                    lambda o: {"points": pts_str(o["pts"])}); tid += 1
    stat["lane"] = len(lane_tracks)
    for fr, ars in arrows.items():
        for a in ars:
            write_track(root, tid, "road_arrow", "polygon", {fr: a}, n, nk, lambda o: {"direction": "unknown"},
                        lambda o: {"points": pts_str(o)}); tid += 1
    stat["road_arrow"] = sum(len(a) for a in arrows.values())
    sign_tracks = link(signs, iou, 0.2)
    for t in sign_tracks:
        write_track(root, tid, "traffic_sign", "box", t, n, nf, lambda o: {"sign_group": "unknown"},
                    lambda o: dict(zip(("xtl", "ytl", "xbr", "ybr"), (f"{max(0, o[0]):.1f}", f"{max(0, o[1]):.1f}",
                                                                      f"{min(1280, o[2]):.1f}", f"{min(720, o[3]):.1f}")))); tid += 1
    stat["traffic_sign"] = len(sign_tracks)
    if args.yolo_dir:
        yp = Path(args.yolo_dir) / f"{args.team}_{clip_dir.name}_prelabel.xml"
        if yp.exists():
            k = 0
            for t in ET.parse(yp).getroot().findall("track"):
                if t.get("label") == "traffic_light":
                    t.set("id", str(tid)); tid += 1; k += 1; root.append(t)
            stat["traffic_light"] = k

    out = out_dir / f"{args.team}_{clip_dir.name}_prelabel_full.xml"
    ET.indent(root); ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    print(f"{clip_dir.name}: {stat} -> {out.name}", flush=True)


if __name__ == "__main__":
    out_dir = Path(args.out); out_dir.mkdir(parents=True, exist_ok=True)
    frames = Path(args.frames)
    for c in args.clips or sorted(d.name for d in frames.iterdir() if d.is_dir()):
        run_clip(frames / c, out_dir)
