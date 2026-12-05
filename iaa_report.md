# Báo cáo đồng thuận (2 overlap clip: c02, c05)

Người gán vòng v0: ann1, ann2, ann3 (3 cặp). Đo bằng `code/iaa.py` (ghép IoU ≥ 0.5 theo từng frame; vạch vẽ dày 20 px). Bảng đầy đủ từng cặp: `iaa_v0.md`.
Giá trị trong bảng là trung bình 3 cặp; ID switch và flicker là tổng.

| Chỉ số | Lớp | v0 · c02 | v0 · c05 | v1 |
|---|---|---|---|---|
| F1 | drivable | 0.33 | 0.33 | chưa đo |
| F1 | lane | 0.23 | 0.32 | chưa đo |
| F1 | traffic_sign | 0.04 | 0.61 | chưa đo |
| F1 | traffic_light | 0.00 | 0.65 | chưa đo |
| F1 | road_arrow | 0.00 | – | chưa đo |
| Độ lệch vạch (px) | lane | 2.8 | 2.0 | chưa đo |
| Cohen's kappa | lane `type` / `color` | 1.00 / 1.00 | 1.00 / 1.00 | chưa đo |
| Cohen's kappa | traffic_sign `sign_group` | 0.00 | 0.25 | chưa đo |
| Cohen's kappa | traffic_light `color` | – | 0.23 | chưa đo |
| ID switch | lane / sign / light | 14 / 0 / 0 | 3 / 12 / 44 | chưa đo |
| Flicker | traffic_light (ann1 / ann2 / ann3) | 0 / 0 / 0 | 6 / 10 / 1 | chưa đo |

## 3 chỗ đồng thuận thấp nhất (v0)
1. **`traffic_sign` ở c02 — F1 0.04.** Số biển mỗi người gán rất khác nhau (ann1 1 hình, ann2 37 hình, ann3 65 hình): guideline v0 không nói biển nhỏ / ở xa có gán hay không. → Quy tắc 8 (v1): gán mọi biển ≥ 12×12 px.
2. **`lane` — F1 0.23 (c02), 0.32 (c05); ID switch 14 ở c02.** Mỗi người hiểu "một vật" của vạch đứt khác nhau: theo dõi từng đoạn sơn (nhiều track ngắn) hay cả vạch (một track). Khi đã ghép được thì vạch rất sát nhau (lệch 2–3 px, kappa loại và màu = 1.00) → bất đồng nằm ở cách chia track, không ở vị trí. → Quy tắc 7 (v1): một vạch đứt = một track.
3. **`drivable` — F1 0.33 ở cả hai clip.** ann1 và ann2 khớp hoàn toàn (F1 1.00), ann3 chỉ vẽ làn của xe mình nên không khớp với ai (F1 0.00). → Quy tắc 6 (v1): `drivable` = cả mặt đường cùng chiều, vẽ qua xe.

Ghi chú khác: kappa `sign_group` và màu đèn thấp (≤ 0.25) chủ yếu do còn nhiều giá trị `unknown` → quy tắc 9 (v1). ID switch đèn / biển ở c05 cao một phần vì một bản gán vẽ bằng Shape (mỗi frame một hình rời) thay vì Track.
