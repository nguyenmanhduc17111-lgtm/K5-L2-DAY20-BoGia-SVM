# teamA · Lab Day 20 · Road dataset (CVAT for video 1.1)

Nhóm BoGia: Nguyễn Mạnh Đức (data lead, ann1) · Chu Việt Hùng (ann2) · Bùi Công Đạt (ann3) · Ngọ Đức Trinh (reviewer) · Đặng Hoàng Gia (guideline owner)

**Ảnh / video (Private, chỉ nhóm và giảng viên):** [Drive của nhóm](https://drive.google.com/drive/folders/1dgDignNaTJ5xbV8MmudkbIc0crTnQz-R) — repo này không chứa ảnh.

## Phân công

### Task của từng người
| Người | Tên task | Ảnh | File pre-label |
|---|---|---|---|
| Nguyễn Mạnh Đức | `teamA_c01` | frames/c01 | `teamA_c01_prelabel_sam3.xml` |
|  | `teamA_c02` | frames/c02 | `teamA_c02_prelabel_sam3.xml` |
| Chu Việt Hùng | `teamA_c03` | frames/c03 | `teamA_c03_prelabel_sam3.xml` |
|  | `teamA_c04` | frames/c04 | `teamA_c04_prelabel_sam3.xml` |
| Bùi Công Đạt | `teamA_c05` | frames/c05 | `teamA_c05_prelabel_sam3.xml` |
|  | `teamA_c06` | frames/c06 | `teamA_c06_prelabel_sam3.xml` |
| Ngọ Đức Trinh | `teamA_c07` | frames/c07 | `teamA_c07_prelabel_sam3.xml` |
|  | `teamA_c08` | frames/c08 | `teamA_c08_prelabel_sam3.xml` |
| Đặng Hoàng Gia | `teamA_c09` | frames/c09 | `teamA_c09_prelabel_sam3.xml` |
|  | `teamA_c10` | frames/c10 | `teamA_c10_prelabel_sam3.xml` |

Overlap clip c02, c05: mỗi người gán nhãn có task riêng `teamA_c02_annN`, `teamA_c05_annN` (ann1 Đức, ann2 Hùng, ann3 Đạt).

### Vai trò
| Vai (round 1) | Người | Việc chính |
|---|---|---|
| Data lead (một người gán nhãn kiêm) | Nguyễn Mạnh Đức | Điều phối Task 0: giữ `sources.csv`, cắt frame, tạo task CVAT, kiểm đủ 10 × 20 frame; trả lời coach về nguồn và giấy phép |
| Người gán nhãn (annotator) ×3 | Nguyễn Mạnh Đức (ann1), Chu Việt Hùng (ann2), Bùi Công Đạt (ann3) | Kiểm và sửa pre-label trên 2 overlap clip và clip riêng. Khi làm overlap clip **không trao đổi** với nhau cho đến Task 5 |
| Reviewer | Ngọ Đức Trinh | Kiểm chéo clip của người khác; chốt team-gold cho overlap clip; kiểm tra mẫu ở Task 6, gồm cả nguồn dữ liệu |
| Guideline owner | Đặng Hoàng Gia | Giữ guideline v0, v1 và nhật ký thay đổi; gửi form đề xuất; quản lý tên file, thư mục, Sheet nhóm |

## Cấu trúc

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
