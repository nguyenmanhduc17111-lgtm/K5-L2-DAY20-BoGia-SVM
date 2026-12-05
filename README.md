# teamA · Lab Day 20 · Road dataset (CVAT for video 1.1)

Nhóm BoGia: Nguyễn Mạnh Đức (data lead, ann1) · Chu Việt Hùng (ann2) · Bùi Công Đạt (ann3) · Ngọ Đức Trinh (reviewer) · Đặng Hoàng Gia (guideline owner)

**Ảnh / video (Private, chỉ nhóm và giảng viên):** [Drive của nhóm](https://drive.google.com/drive/folders/1dgDignNaTJ5xbV8MmudkbIc0crTnQz-R) — repo này không chứa ảnh.

| Thư mục / file | Nội dung |
|---|---|
| `code/` | `check_dataset.py` (kiểm tra 10 clip × 20 frame), `prelabel_*.py` (YOLO11, Mask2Former, SAM3), `iaa.py` + `test_iaa.py` (đo đồng thuận), `cvat_labels.json` (5 nhãn) |
| `prelabel/prelabel_report.md` | model pre-label, số giữ / sửa / xoá / bỏ sót |
| `cvat_export/` | nhãn người gán, export CVAT for video 1.1 |
| `guideline/` | guideline v0 → v1, changelog |
| `sources.csv` | nguồn 10 clip |
| `edge_cases.csv`, `qc2_sheet.csv`, `iaa_report.md`, `decision.md` | ca khó, QC, đồng thuận, quyết định Release / Hold / Rework |

Chạy:
```
python code/check_dataset.py
python code/test_iaa.py
python code/iaa.py --clip c02
```
