"""Pre-label traffic_light / traffic_sign bang YOLO (COCO) + ByteTrack -> file CVAT for video 1.1.

Chay tren Kaggle (Notebook, bat Internet; GPU T4 neu co, khong co cung chay duoc tren CPU):
    !pip install -q ultralytics
    !python prelabel_kaggle.py --frames /kaggle/input/teama-frames/frames --clips c03
Ket qua: /kaggle/working/prelabel/teamA_c03_prelabel.xml  -> upload vao task CVAT (dinh dang "CVAT 1.1").

Gioi han (ghi vao prelabel_report.md): model COCO chi biet 'traffic light' va 'stop sign';
khong biet nhom bien Viet Nam, khong co lane / drivable / road_arrow -> phan do nguoi gan.
Mau den doan bang mau HSV (heuristic), sai nhieu voi den dem nguoc / den bi loa.
"""
import argparse, colorsys
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image
from ultralytics import YOLO

COCO_TO_LABEL = {9: "traffic_light", 11: "traffic_sign"}   # 9 = traffic light, 11 = stop sign

ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True, help="thu muc chua c01..c10")
ap.add_argument("--clips", nargs="*", help="vd: c03 c06 (mac dinh: tat ca)")
ap.add_argument("--team", default="teamA")
ap.add_argument("--model", default="yolo11x.pt")
ap.add_argument("--conf", type=float, default=0.1)
ap.add_argument("--imgsz", type=int, default=1280, help="1280 de bat vat nho (den, bien o xa)")
ap.add_argument("--tracker", default="bytetrack.yaml")
ap.add_argument("--out", default="/kaggle/working/prelabel")
args = ap.parse_args()


def light_color(img, box):
    """Doan mau den: dem pixel sang theo dai mau (HSV)."""
    x1, y1, x2, y2 = map(int, box)
    crop = img.crop((x1, y1, x2, y2)).convert("RGB").resize((24, 48))
    cnt = {"red": 0, "yellow": 0, "green": 0}
    for r, g, b in list(crop.getdata()):
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < 0.4 or v < 0.5:
            continue
        h *= 360
        if h < 20 or h > 340: cnt["red"] += 1
        elif h < 65:          cnt["yellow"] += 1
        elif 90 < h < 200:    cnt["green"] += 1
    best = max(cnt, key=cnt.get)
    return best if cnt[best] >= 8 else "unknown"


def run_clip(model, clip_dir, out_dir):
    files = sorted(clip_dir.glob("*.jpg"))          # CVAT xep anh theo ten -> frame 0..19
    n = len(files)
    tracks = {}                                       # track_id -> {label, frames:{f: (box, attrs)}}
    model.predictor = None                            # reset tracker giua cac clip
    for f_idx, f in enumerate(files):
        res = model.track(str(f), persist=True, tracker=args.tracker, conf=args.conf, imgsz=args.imgsz,
                          classes=list(COCO_TO_LABEL), verbose=False)[0]
        if res.boxes.id is None:
            continue
        img = Image.open(f)
        for box, cls, tid in zip(res.boxes.xyxy.tolist(), res.boxes.cls.tolist(), res.boxes.id.tolist()):
            label = COCO_TO_LABEL[int(cls)]
            attrs = {"color": light_color(img, box)} if label == "traffic_light" else {"sign_group": "unknown"}
            t = tracks.setdefault(int(tid), {"label": label, "frames": {}})
            t["frames"][f_idx] = (box, attrs)

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(ET.SubElement(root, "meta"), "task")
    ET.SubElement(meta, "size").text = str(n)
    ET.SubElement(meta, "mode").text = "interpolation"

    def add_box(tr, fr, box, attrs, outside):
        el = ET.SubElement(tr, "box", frame=str(fr), keyframe="1", outside=str(int(outside)), occluded="0",
                           xtl=f"{box[0]:.2f}", ytl=f"{box[1]:.2f}", xbr=f"{box[2]:.2f}", ybr=f"{box[3]:.2f}",
                           z_order="0")
        for k, v in attrs.items():
            ET.SubElement(el, "attribute", name=k).text = v

    for new_id, (tid, t) in enumerate(sorted(tracks.items())):
        tr = ET.SubElement(root, "track", id=str(new_id), label=t["label"], source="auto")
        frs = sorted(t["frames"])
        for i, fr in enumerate(frs):
            box, attrs = t["frames"][fr]
            add_box(tr, fr, box, attrs, False)
            nxt = frs[i + 1] if i + 1 < len(frs) else None
            # vat bien mat (giua chung hoac sau frame cuoi) -> danh dau outside
            if (nxt is None and fr + 1 < n) or (nxt is not None and nxt > fr + 1):
                add_box(tr, fr + 1, box, attrs, True)

    out = out_dir / f"{args.team}_{clip_dir.name}_prelabel.xml"
    ET.indent(root)
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    by_label = {}
    for t in tracks.values():
        by_label[t["label"]] = by_label.get(t["label"], 0) + 1
    print(f"{clip_dir.name}: {n} frame, {len(tracks)} track {by_label} -> {out}")


if __name__ == "__main__":
    out_dir = Path(args.out); out_dir.mkdir(parents=True, exist_ok=True)
    frames = Path(args.frames)
    clips = args.clips or sorted(d.name for d in frames.iterdir() if d.is_dir())
    for c in clips:
        run_clip(YOLO(args.model), frames / c, out_dir)   # model moi cho moi clip -> ID tracker doc lap
