# Báo cáo đồng thuận (2 overlap clip: c02, c05)

Người gán vòng v0: ann1, ann2, ann3 (3 cặp). Đo bằng `code/iaa.py` (ghép IoU ≥ 0.5 theo từng frame; vạch vẽ dày 20 px). Bảng đầy đủ từng cặp: `iaa_v0.md`.
Giá trị trong bảng là trung bình 3 cặp; ID switch và flicker là tổng.

| Chỉ số | Lớp | v0 · c02 | v0 · c05 | v1 |
|---|---|---|---|---|
| F1 | drivable | 0.33 | 0.33 | xem bảng dưới |
| F1 | lane | 0.23 | 0.32 | xem bảng dưới |
| F1 | traffic_sign | 0.04 | 0.61 | xem bảng dưới |
| F1 | traffic_light | 0.00 | 0.65 | xem bảng dưới |
| F1 | road_arrow | 0.00 | – | xem bảng dưới |
| Độ lệch vạch (px) | lane | 2.8 | 2.0 | xem bảng dưới |
| Cohen's kappa | lane `type` / `color` | 1.00 / 1.00 | 1.00 / 1.00 | xem bảng dưới |
| Cohen's kappa | traffic_sign `sign_group` | 0.00 | 0.25 | xem bảng dưới |
| Cohen's kappa | traffic_light `color` | – | 0.23 | xem bảng dưới |
| ID switch | lane / sign / light | 14 / 0 / 0 | 3 / 12 / 44 | xem bảng dưới |
| Flicker | traffic_light (ann1 / ann2 / ann3) | 0 / 0 / 0 | 6 / 10 / 1 | xem bảng dưới |

## So với team-gold (v0 → v1)
Vòng v1 chỉ có một bản gán lại (ann1: `teamA_c02_ann1_v1.xml`, `teamA_c05_ann1_v1.xml`), nên không đo được đồng thuận giữa người ở v1. Thay vào đó so từng bản với team-gold (`teamA_c02_gold.xml`, `teamA_c05_gold.xml`; chốt bằng đa số 2/3 + guideline v1, `code/make_gold_draft.py`).
Lưu ý: team-gold lấy `drivable` theo ann1 và `lane` theo ann3, nên các ô đó bằng 1.00 theo cách dựng.

| Bản | Clip | F1 drivable | F1 lane | F1 traffic_sign | F1 traffic_light | Kappa sign_group | Kappa màu đèn | ID switch đèn | Flicker đèn |
|---|---|---|---|---|---|---|---|---|---|
| ann1 v0 | c02 | 1.00 | 0.00 | 0.07 | 0.00 | 1.00 | – | 0 | 0 |
| ann2 v0 | c02 | 1.00 | 0.00 | 0.12 | – | 0.00 | – | – | 0 |
| ann3 v0 | c02 | 0.00 | 1.00 | 0.60 | – | 0.92 | – | – | 0 |
| **ann1 v1** | c02 | 1.00 | **0.76** | 0.07 | 0.00 | 1.00 | – | 0 | 0 |
| ann1 v0 | c05 | 1.00 | 0.65 | 0.82 | 0.81 | 0.51 | 0.22 | 6 | 6 |
| ann2 v0 | c05 | 1.00 | 0.12 | 0.54 | 0.69 | 0.11 | 0.83 | 4 | 10 |
| ann3 v0 | c05 | 0.00 | 1.00 | 0.99 | 0.89 | 0.50 | 0.50 | 0 | 1 |
| **ann1 v1** | c05 | 1.00 | **0.93** | 0.82 | 0.81 | 0.51 | 0.22 | 6 | 6 |

v0 → v1 (ann1): F1 `lane` so với gold tăng 0.00 → 0.76 (c02) và 0.65 → 0.93 (c05) nhờ quy tắc 7 (gộp vạch đứt thành một track). Biển ở c02 (0.07) và màu đèn ở c05 (kappa 0.22, flicker 6) chưa được sửa trong bản v1.

## 3 chỗ đồng thuận thấp nhất (v0)
1. **`traffic_sign` ở c02 — F1 0.04.** Số biển mỗi người gán rất khác nhau (ann1 1 hình, ann2 37 hình, ann3 65 hình): guideline v0 không nói biển nhỏ / ở xa có gán hay không. → Quy tắc 8 (v1): gán mọi biển ≥ 12×12 px.
2. **`lane` — F1 0.23 (c02), 0.32 (c05); ID switch 14 ở c02.** Mỗi người hiểu "một vật" của vạch đứt khác nhau: theo dõi từng đoạn sơn (nhiều track ngắn) hay cả vạch (một track). Khi đã ghép được thì vạch rất sát nhau (lệch 2–3 px, kappa loại và màu = 1.00) → bất đồng nằm ở cách chia track, không ở vị trí. → Quy tắc 7 (v1): một vạch đứt = một track.
3. **`drivable` — F1 0.33 ở cả hai clip.** ann1 và ann2 khớp hoàn toàn (F1 1.00), ann3 chỉ vẽ làn của xe mình nên không khớp với ai (F1 0.00). → Quy tắc 6 (v1): `drivable` = cả mặt đường cùng chiều, vẽ qua xe.

Ghi chú khác: kappa `sign_group` và màu đèn thấp (≤ 0.25) chủ yếu do còn nhiều giá trị `unknown` → quy tắc 9 (v1). ID switch đèn / biển ở c05 cao một phần vì một bản gán vẽ bằng Shape (mỗi frame một hình rời) thay vì Track.
