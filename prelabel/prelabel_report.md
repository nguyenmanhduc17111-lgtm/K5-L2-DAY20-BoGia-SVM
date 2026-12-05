# Báo cáo pre-label — teamA

## Model
| Lớp | Model | Ghi chú |
|---|---|---|
| `traffic_light` | YOLO11x (COCO, lớp 9) + ByteTrack, imgsz 1280, conf 0.1 | Màu đèn đoán bằng HSV (heuristic) |
| `traffic_sign` | YOLO11x (COCO, lớp 11 = stop sign) | COCO chỉ có biển STOP |
| `drivable`, `lane`, `road_arrow` | Mask2Former Swin-L (Mapillary Vistas, phân đoạn ngữ nghĩa) → polygon / polyline ở keyframe 0, 5, 10, 15, 19 | Vạch: gom mảnh thẳng hàng, đoán dashed/solid và màu |
| `traffic_sign` (thay YOLO) | Mask2Former, lớp "Traffic Sign (Front)" → khung, nối ID theo IoU | Bắt được biển Việt Nam; biển sát nhau bị gộp 1 khung |

- Chạy trên Kaggle, code: `code/prelabel_kaggle.py`. Lần 1 (yolo11s, imgsz 640): 9 track ở 2/10 clip. Lần 2 (yolo11x, imgsz 1280, ngưỡng tracker 0.1): 30 track ở 5/10 clip → dùng lần 2.
- Lần 3: YOLO giữ lại cho đèn; Mask2Former cho 4 lớp còn lại. Code: `code/prelabel_road.py`. File: `raw_prelabel/teamA_cXX_prelabel_full.xml`.
- Lần 4 (**bản dùng cho Round 1**): SAM3 cho cả 5 lớp — xem mục Lần 4.
- Dự phòng của lớp? Không.

## Lần 3 — Mask2Former + YOLO (prelabel_full, đếm tự động)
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

## Lần 4 — SAM3 (bản dùng cho Round 1)
| Lớp | Model | Ghi chú |
|---|---|---|
| cả 5 lớp | SAM3 (`facebook/sam3`, Hugging Face), tách video theo câu chữ: "road", "lane marking", "arrow marking on the road", "traffic sign", "traffic light" | SAM3 giữ ID qua các frame → gần như hết track 1 frame |

- Code: `code/prelabel_sam3.py`, chạy trên Kaggle (GPU T4). Polygon / polyline đặt keyframe cách 5 frame (c06–c10) hoặc 2 frame (`--kf-step 2`, c01–c05). Màu đèn đoán bằng HSV.
- File: `prelabel/sam3/` (keyframe 5) và `prelabel/sam3_kf2/` (keyframe 2) — để trên Drive, không đưa lên Git.

| Clip | drivable | lane | road_arrow | traffic_sign | traffic_light |
|---|---|---|---|---|---|
| c01 | 1 | 5 | 4 | 2 | 1 |
| c02 | 1 | 5 | 5 | 4 | 1 |
| c03 | 1 | 1 | 5 | 5 | 5 |
| c04 | 1 | 3 | 39 | 15 | 2 |
| c05 | 1 | 1 | 2 | 6 | 5 |
| c06 | 1 | 2 | 7 | 7 | 6 |
| c07 | 1 | 0 | 8 | 1 | 1 |
| c08 | 1 | 3 | 3 | 21 | 2 |
| c09 | 1 | 4 | 20 | 9 | 1 |
| c10 | 1 | 3 | 29 | 8 | 0 |

- So với Mask2Former: track biển / đèn chỉ 1 frame giảm từ 73% xuống gần 0 (c05: 0/11).
- Lỗi chính: **`road_arrow` gần như toàn bộ là đoạn vạch đứt bị nhận nhầm** (c04: 39, c09: 20, c10: 29); `lane` hay sót vạch đứt giữa đường. Người gán xoá `road_arrow` sai (c01, c02, c05 xoá bằng script sau khi người gán xem ảnh xác nhận).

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

## Đánh giá trên clip thử c03 (pre-label SAM3 keyframe 2 → bản nộp `cvat_export/teamA_c03.xml`)
Đếm theo track, ghép track máy với track người bằng IoU ≥ 0.5 ở ≥ nửa số frame chung. Giữ = khung lệch ít (IoU trung bình ≥ 0.9), cùng frame, cùng thuộc tính; Sửa = ghép được nhưng đã chỉnh; Xoá = track máy không còn trong bản nộp; Bỏ sót = track người vẽ thêm.

| Giữ | Sửa | Xoá | Bỏ sót | ID switch trước khi sửa |
|---|---|---|---|---|
| 6 | 5 | 7 | 3 | 0 |

- Máy: 18 track → bản nộp: 14 track.
- Giữ: `drivable` 1, `traffic_light` 5. Sửa: `traffic_sign` 3, `lane` 1, `road_arrow` 1. Xoá: `road_arrow` 5 (vạch đứt nhận nhầm), `traffic_sign` 2. Bỏ sót: `lane` 2, `road_arrow` 1.
- F1 máy so với bản nộp: drivable 1.00, traffic_light 1.00, traffic_sign 0.98, lane 0.31, road_arrow 0.07.

## 3 chỗ model bỏ sót (đưa vào edge_cases.csv)
1. **Vạch đứt giữa đường** (c03, c02, c09): SAM3 chỉ bắt vạch mép liền; người gán vẽ thêm 2 track `lane` ở c03.
2. **Mũi tên sơn thật ở đáy hình c10** (cạnh chữ "DVK JOURNEY"): bị bộ lọc vùng đáy (> 0.88 chiều cao, dùng để bỏ watermark) loại mất.
3. **Biển cảnh báo màu cam ở c10** (khoảng x 995, y 470) và **biển tròn trên cột trái ở c09**: biển nhỏ, ở xa, không có trong pre-label.

## Lý do chốt pre-label cho Round 1 (2 dòng)
Chốt SAM3 vì là model duy nhất bắt được cả 5 lớp trên cảnh Việt Nam và giữ ID qua frame (track biển / đèn 1 frame gần 0, so với 73% của Mask2Former); đèn, biển, drivable ở c03 gần như chỉ cần giữ hoặc chỉnh nhẹ.
Không tin `road_arrow` của SAM3 (đa số là vạch đứt) và phải vẽ thêm vạch đứt giữa đường; thuộc tính (`sign_group`, `direction`) máy để `unknown`, người gán điền.
