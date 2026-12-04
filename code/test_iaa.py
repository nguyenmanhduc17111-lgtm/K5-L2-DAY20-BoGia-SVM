"""Kiem tra iaa.py bang vi du tinh tay (4 frame).

Nguoi 1 (ann1)                         | Nguoi 2 (ann2)
den  [100,100,120,140] f0-3, mau        | cung khung, mau red ca 4 frame,
     red, red, green, red (flicker 1)   | nhung tach 2 track: f0-1 va f2-3 (-> ID switch 1)
bien [300,100,340,140] f0-3             | bien [310,100,350,140] f0-3 (IoU = 1200/2000 = 0.6 -> khop)
                                        | + bien thua [600,100,640,140] f0-3
vach x=500, y 400->700, type dashed     | vach x=504 (lech 4 px), type dashed

Tinh tay:
- den : khop 4/4 -> P=R=F1=1. Kappa mau: cap (r,r),(r,r),(g,r),(r,r): Po=0.75;
        Pe = P1(r)*P2(r) + P1(g)*P2(g) = 0.75*1 + 0.25*0 = 0.75 -> kappa = 0. ID switch = 1. Flicker ann1 = 1.
- bien: ann1 4 hinh, ann2 8 hinh, khop 4 -> P=4/4=1, R=4/8=0.5, F1 = 2*1*0.5/1.5 = 0.667.
- vach: khop 4/4, F1=1, lech = 4.0 px, kappa type = 1.

Chay:  python code/test_iaa.py
"""
import sys, tempfile
from pathlib import Path
sys.argv = ["x", "--clip", "x"]
sys.path.insert(0, str(Path(__file__).parent))
import iaa

HEAD = '<?xml version="1.0" encoding="utf-8"?><annotations><version>1.1</version><meta><task><size>4</size></task></meta>'


def box(f, b, attrs="", outside=0):
    return (f'<box frame="{f}" keyframe="1" outside="{outside}" occluded="0" xtl="{b[0]}" ytl="{b[1]}" '
            f'xbr="{b[2]}" ybr="{b[3]}">{attrs}</box>')


def col(c):
    return f'<attribute name="color">{c}</attribute>'


sg = '<attribute name="sign_group">unknown</attribute>'
L, S1, S2, S3 = [100, 100, 120, 140], [300, 100, 340, 140], [310, 100, 350, 140], [600, 100, 640, 140]


def lane(x, tid):
    pts = "".join(f'<polyline frame="{f}" keyframe="1" outside="0" occluded="0" points="{x},400;{x},700">'
                  '<attribute name="type">dashed</attribute><attribute name="color">white</attribute></polyline>' for f in range(4))
    return f'<track id="{tid}" label="lane">{pts}</track>'


ann1 = (HEAD
        + '<track id="0" label="traffic_light">' + "".join(box(f, L, col(c)) for f, c in enumerate(["red", "red", "green", "red"])) + "</track>"
        + '<track id="1" label="traffic_sign">' + "".join(box(f, S1, sg) for f in range(4)) + "</track>"
        + lane(500, 2) + "</annotations>")
ann2 = (HEAD
        + '<track id="5" label="traffic_light">' + box(0, L, col("red")) + box(1, L, col("red")) + box(2, L, col("red"), 1) + "</track>"
        + '<track id="6" label="traffic_light">' + box(2, L, col("red")) + box(3, L, col("red")) + "</track>"
        + '<track id="7" label="traffic_sign">' + "".join(box(f, S2, sg) for f in range(4)) + "</track>"
        + '<track id="8" label="traffic_sign">' + "".join(box(f, S3, sg) for f in range(4)) + "</track>"
        + lane(504, 9) + "</annotations>")

with tempfile.TemporaryDirectory() as d:
    p1, p2 = Path(d, "a1.xml"), Path(d, "a2.xml")
    p1.write_text(ann1, encoding="utf-8"); p2.write_text(ann2, encoding="utf-8")
    A, n = iaa.load(p1); B, _ = iaa.load(p2)
    st = iaa.compare(A, B, n)
    fl = iaa.flicker(A, n)

checks = [
    ("den F1 = 1", st["traffic_light"]["F1"], 1.0),
    ("den kappa = 0", st["traffic_light"]["kappa"], 0.0),
    ("den ID switch = 1", st["traffic_light"]["id_switch"], 1),
    ("bien P = 1", st["traffic_sign"]["P"], 1.0),
    ("bien R = 0.5", st["traffic_sign"]["R"], 0.5),
    ("bien F1 = 0.667", round(st["traffic_sign"]["F1"], 3), 0.667),
    ("vach F1 = 1", st["lane"]["F1"], 1.0),
    ("vach lech = 4.0 px", round(st["lane"]["dev_px"], 1), 4.0),
    ("vach kappa type = 1", st["lane"]["kappa"], 1.0),
    ("flicker ann1 den = 1", fl.get("traffic_light"), 1),
]
ok = True
for name, got, exp in checks:
    good = abs(got - exp) < 1e-6
    ok &= good
    print(f"{'OK ' if good else 'SAI'}  {name:22} code = {got}")
print("\nTAT CA DUNG" if ok else "\nCO CHO SAI")
