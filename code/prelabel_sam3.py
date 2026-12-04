"""Pre-label ca 5 lop bang SAM3 (video, prompt bang chu) -> CVAT for video 1.1.

SAM3 nhan cau chu (vd "traffic sign"), tim moi vat khop trong video va GIU ID qua cac frame.
Moi lop chay 1 phien video rieng:
  traffic_sign / traffic_light -> khung moi frame (ID cua SAM3 = ID track)
  drivable  -> hop cac mask "road" -> polygon o keyframe 0,5,10,15,19
  lane      -> moi mask vach -> duong tam (polyline) o keyframe; dashed/solid, mau vang/trang
  road_arrow-> mask -> polygon o keyframe

Kaggle: GPU T4, Internet On, Secret HF_TOKEN (da duoc duyet quyen facebook/sam3).
    !python prelabel_sam3.py --frames FRAMES --out /kaggle/working/prelabel_sam3 [--clips c05] [--vis]
"""
import argparse, colorsys
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np, cv2, torch
from PIL import Image, ImageDraw
from transformers import Sam3VideoModel, Sam3VideoProcessor

ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True)
ap.add_argument("--clips", nargs="*")
ap.add_argument("--team", default="teamA")
ap.add_argument("--out", default="/kaggle/working/prelabel_sam3")
ap.add_argument("--model", default="facebook/sam3")
ap.add_argument("--thr", type=float, default=0.4, help="nguong diem cua SAM3")
ap.add_argument("--vis", action="store_true")
ap.add_argument("--kf-step", type=int, default=5, help="khoang cach keyframe cho drivable/lane/road_arrow")
args = ap.parse_args()

PROMPTS = {
    "drivable": "road",
    "lane": "lane marking",
    "road_arrow": "arrow marking on the road",
    "traffic_sign": "traffic sign",
    "traffic_light": "traffic light",
}
KF = sorted(set(list(range(0, 20, args.kf_step)) + [19]))
dev = "cuda" if torch.cuda.is_available() else "cpu"
DT = torch.bfloat16 if dev == "cuda" and torch.cuda.is_bf16_supported() else torch.float32
proc = Sam3VideoProcessor.from_pretrained(args.model)
model = Sam3VideoModel.from_pretrained(args.model).to(dev, dtype=DT).eval()
print("device", dev, DT, flush=True)


def to_np(x):
    return x.detach().float().cpu().numpy() if torch.is_tensor(x) else np.asarray(x)


@torch.no_grad()
def run_prompt(frames, text, H, W):
    """-> {frame_idx: {obj_id: (box[4], mask HxW bool, score)}}"""
    sess = proc.init_video_session(video=frames, inference_device=dev, processing_device="cpu",
                                   video_storage_device="cpu", dtype=DT)
    sess = proc.add_text_prompt(inference_session=sess, text=text)
    res = {}
    for mo in model.propagate_in_video_iterator(inference_session=sess, max_frame_num_to_track=len(frames)):
        po = proc.postprocess_outputs(sess, mo)
        objs = {}
        for oid, sc, box, m in zip(po["object_ids"], po["scores"], po["boxes"], po["masks"]):
            sc = float(to_np(sc))
            if sc < args.thr:
                continue
            m = to_np(m).squeeze() > 0.5
            if m.shape != (H, W):
                m = cv2.resize(m.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
            if m.sum() < 20:
                continue
            objs[int(to_np(oid))] = ([float(v) for v in to_np(box).ravel()[:4]], m, sc)
        res[int(mo.frame_idx)] = objs
    return res


# ---------- chuyen mask -> hinh ----------
def mask_poly(m, eps=0.004):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return None
    c = max(cs, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, max(1.5, eps * cv2.arcLength(c, True)), True)
    return c[:, 0, :].astype(float).tolist() if len(c) >= 3 else None


def mask_lane(m, hsv):
    ys, xs = np.nonzero(m)
    if ys.max() - ys.min() < 30:
        return None
    f = np.poly1d(np.polyfit(ys, xs, 2 if len(np.unique(ys)) > 30 else 1))
    yy = np.linspace(ys.min(), ys.max(), 5)
    n_parts = cv2.connectedComponents(m.astype(np.uint8))[0] - 1
    px = hsv[ys, xs]
    yellow = np.mean((px[:, 0] > 12) & (px[:, 0] < 40) & (px[:, 1] > 80)) > 0.4
    return {"pts": [[float(f(y)), float(y)] for y in yy], "type": "dashed" if n_parts >= 2 else "solid",
            "color": "yellow" if yellow else "white"}


def light_color(img, box):
    x1, y1, x2, y2 = map(int, box)
    crop = img.crop((x1, y1, max(x1 + 1, x2), max(y1 + 1, y2))).convert("RGB").resize((24, 48))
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


def pts_str(pts):
    return ";".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def write_track(root, tid, label, kind, frames, next_f, attrs_of, geom_of):
    tr = ET.SubElement(root, "track", id=str(tid), label=label, source="auto")
    frs = sorted(frames)
    for i, fr in enumerate(frs):
        emit = [(fr, 0)]
        nxt = next_f(fr)
        if nxt is not None and (i + 1 == len(frs) or frs[i + 1] != nxt):
            emit.append((nxt, 1))
        for f_out, outside in emit:
            el = ET.SubElement(tr, kind, frame=str(f_out), keyframe="1", outside=str(outside), occluded="0",
                               z_order="0", **geom_of(frames[fr]))
            for k, v in attrs_of(frames[fr]).items():
                ET.SubElement(el, "attribute", name=k).text = v


def box_geom(b):
    x1, y1, x2, y2 = b
    return {"xtl": f"{max(0, x1):.1f}", "ytl": f"{max(0, y1):.1f}", "xbr": f"{min(1280, x2):.1f}", "ybr": f"{min(720, y2):.1f}"}


def run_clip(clip_dir, out_dir):
    files = sorted(clip_dir.glob("*.jpg")); n = len(files)
    frames = [Image.open(f).convert("RGB") for f in files]
    W, H = frames[0].size
    hsv = {k: cv2.cvtColor(np.array(frames[k]), cv2.COLOR_RGB2HSV) for k in KF if k < n}
    nk = lambda fr: next((k for k in KF if k > fr and k < n), None)
    nf = lambda fr: fr + 1 if fr + 1 < n else None
    det = {lab: run_prompt(frames, text, H, W) for lab, text in PROMPTS.items()}

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(ET.SubElement(root, "meta"), "task")
    ET.SubElement(meta, "size").text = str(n); ET.SubElement(meta, "mode").text = "interpolation"
    tid, stat = 0, {}

    # drivable: hop moi mask "road" -> 1 polygon / keyframe
    drv = {}
    for k in KF:
        objs = det["drivable"].get(k, {})
        if objs:
            u = np.any([m for _, m, _ in objs.values()], axis=0)
            p = mask_poly(cv2.morphologyEx(u.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)))
            if p: drv[k] = p
    if drv:
        write_track(root, tid, "drivable", "polygon", drv, nk, lambda o: {}, lambda o: {"points": pts_str(o)}); tid += 1
    stat["drivable"] = int(bool(drv))

    # lane / road_arrow: theo ID cua SAM3, chi o keyframe; bo vung day hinh (chu in, watermark)
    for lab in ("lane", "road_arrow"):
        by_id = {}
        for k in KF:
            for oid, (box, m, sc) in det[lab].get(k, {}).items():
                if (box[1] + box[3]) / 2 > 0.88 * H:
                    continue
                g = mask_lane(m, hsv[k]) if lab == "lane" else mask_poly(m, 0.01)
                if g:
                    by_id.setdefault(oid, {})[k] = g
        for oid, fr_map in by_id.items():
            if lab == "lane":
                write_track(root, tid, "lane", "polyline", fr_map, nk, lambda o: {"type": o["type"], "color": o["color"]},
                            lambda o: {"points": pts_str(o["pts"])})
            else:
                write_track(root, tid, "road_arrow", "polygon", fr_map, nk, lambda o: {"direction": "unknown"},
                            lambda o: {"points": pts_str(o)})
            tid += 1
        stat[lab] = len(by_id)

    # sign / light: khung moi frame, ID cua SAM3
    lens = []
    for lab in ("traffic_sign", "traffic_light"):
        by_id = {}
        for fr, objs in det[lab].items():
            for oid, (box, m, sc) in objs.items():
                by_id.setdefault(oid, {})[fr] = box
        for oid, fr_map in by_id.items():
            if lab == "traffic_light":
                write_track(root, tid, lab, "box", fr_map, nf, lambda b, fm=fr_map: {"color": "unknown"}, box_geom)
                tr = root[-1]
                for el in tr.findall("box"):
                    b = [float(el.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")]
                    el.find("attribute").text = light_color(frames[int(el.get("frame"))], b)
            else:
                write_track(root, tid, lab, "box", fr_map, nf, lambda b: {"sign_group": "unknown"}, box_geom)
            tid += 1; lens.append(len(fr_map))
        stat[lab] = len(by_id)
    stat["box_1frame"] = sum(1 for x in lens if x == 1)

    out = out_dir / f"{args.team}_{clip_dir.name}_prelabel_sam3.xml"
    ET.indent(root); ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    print(f"{clip_dir.name}: {stat}", flush=True)

    if args.vis:   # ve ket qua XML len frame 10
        im = frames[10].copy(); d = ImageDraw.Draw(im)
        C = {"drivable": (0, 200, 255), "lane": (255, 0, 0), "road_arrow": (255, 0, 255),
             "traffic_sign": (255, 220, 0), "traffic_light": (0, 255, 0)}
        for t in root.findall("track"):
            s = next((s for s in t if int(s.get("frame")) == 10 and s.get("outside") == "0"), None)
            if s is None: continue
            c = C[t.get("label")]
            if s.tag == "box":
                d.rectangle([float(s.get(k)) for k in ("xtl", "ytl", "xbr", "ybr")], outline=c, width=3)
            else:
                p = [tuple(map(float, q.split(","))) for q in s.get("points").split(";")]
                d.polygon(p, outline=c, width=3) if s.tag == "polygon" else d.line(p, fill=c, width=4)
        im.save(out_dir / f"vis_sam3_{clip_dir.name}_f010.jpg")


if __name__ == "__main__":
    out_dir = Path(args.out); out_dir.mkdir(parents=True, exist_ok=True)
    root_dir = Path(args.frames)
    for c in args.clips or sorted(d.name for d in root_dir.iterdir() if d.is_dir()):
        run_clip(root_dir / c, out_dir)
        torch.cuda.empty_cache()
