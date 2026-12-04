# Báo cáo pre-label — teamA

## Model
| Lớp | Model | Ghi chú |
|---|---|---|
| `traffic_light` | YOLO11x (COCO, lớp 9) + ByteTrack, imgsz 1280, conf 0.1 | Màu đèn đoán bằng HSV (heuristic) |
| `traffic_sign` | YOLO11x (COCO, lớp 11 = stop sign) | COCO chỉ có biển STOP |
| `drivable`, `lane`, `road_arrow` | Mask2Former Swin-L (Mapillary Vistas, phân đoạn ngữ nghĩa) → polygon / polyline ở keyframe 0, 5, 10, 15, 19 | Vạch: gom mảnh thẳng hàng, đoán dashed/solid và màu |
| `traffic_sign` (thay YOLO) | Mask2Former, lớp "Traffic Sign (Front)" → khung, nối ID theo IoU | Bắt được biển Việt Nam; biển sát nhau bị gộp 1 khung |

- Chạy trên Kaggle, code: `code/prelabel_kaggle.py`. Lần 1 (yolo11s, imgsz 640): 9 track ở 2/10 clip. Lần 2 (yolo11x, imgsz 1280, ngưỡng tracker 0.1): 30 track ở 5/10 clip → dùng lần 2.
- Lần 3 (bản dùng cho Round 1): YOLO giữ lại cho đèn; Mask2Former cho 4 lớp còn lại. Code: `code/prelabel_road.py`. File: `raw_prelabel/teamA_cXX_prelabel_full.xml`.
- Dự phòng của lớp? Không.

## Kết quả bản dùng cho Round 1 (prelabel_full, đếm tự động)
| Clip | drivable | lane | road_arrow | traffic_sign | traffic_light | Biển chỉ 1 frame |
|---|---|---|---|---|---|---|
| c01 | 1 | 9 | 0 | 1 | 0 | 1 |
| c02 | 1 | 2 | 2 | 28 | 0 | 20 |
| c03 | 1 | 2 | 1 | 6 | 5 | 2 |
| c04 | 1 | 6 | 1 | 25 | 0 | 15 |
| c05 | 1 | 1 | 2 | 12 | 8 | 6 |
| c06 | 1 | 1 | 4 | 13 | 13 | 8 |
| c07 | 1 | 1 | 3 | 8 | 0 | 8 |
| c08 | 1 | 5 | 2 | 20 | 0 | 17 |
| c09 | 1 | 2 | 1 | 40 | 0 | 34 |
| c10 | 1 | 3 | 5 | 24 | 0 | 18 |
| **Tổng** | **10** | **32** | **21** | **177** | **26** | **129 (73%)** |

- 5/5 lớp đã có pre-label; 10/10 clip có track (trước: 5/10).
- 129/177 track biển (73%) chỉ 1 frame → nhận dạng nhấp nháy giữa các frame, người gán phải gộp (phím M) hoặc xoá.
- `drivable` cắt vòng quanh xe → cần quy tắc trong guideline (xem EC06).

## Lần 2 — chỉ YOLO (để so sánh)
| Clip | Track | Đèn | Biển | Track chỉ 1 frame |
|---|---|---|---|---|
| c03 | 5 | 5 | 0 | 3 |
| c05 | 8 | 8 | 0 | 2 |
| c06 | 13 | 13 | 0 | 10 |
| c08 | 3 | 0 | 3 | 3 |
| c09 | 1 | 0 | 1 | 1 |
| c01, c02, c04, c07, c10 | 0 | 0 | 0 | 0 |
| **Tổng** | **30** | **26** | **4** | **19 (63%)** |

- 5/10 clip không có track nào; 0 biển báo Việt Nam được nhận đúng nhóm (model không có lớp biển VN).
- 19/30 track (63%) chỉ sống 1 frame → tracker đứt ID hoặc phát hiện nhầm (nghi đèn hậu xe máy ở c06 ban đêm).

## Đánh giá trên clip thử c03 (người đếm: Đức + Trinh) — ĐIỀN SAU KHI SỬA
| Giữ | Sửa | Xoá | Bỏ sót | ID switch trước khi sửa |
|---|---|---|---|---|
| | | | | |

## 3 chỗ model bỏ sót (đưa vào edge_cases.csv)
1.
2.
3.

## Lý do chốt pre-label cho Round 1 (2 dòng)
Dùng YOLO11x cho đèn vì tiết kiệm thời gian vẽ khung ở c05, c06; biển, vạch, vùng xe chạy gán tay vì model gần như không nhận ra trên cảnh Việt Nam.
Mọi track 1 frame phải được kiểm: xoá nếu sai, gộp vào track dài nếu là cùng một đèn.
