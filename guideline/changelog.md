# Changelog guideline

| Phiên bản | Thay đổi | Mã form (CR) | Lớp bị ảnh hưởng | Số track ảnh hưởng |
|---|---|---|---|---|
| v0 → v1 | Quy tắc 6: `drivable` = cả mặt đường cùng chiều, vẽ qua xe (ann1 vẽ cả đường, ann3 chỉ vẽ làn mình → F1 0.00) | chưa gửi (không có link form) | drivable | 2 track (c02_ann3, c05_ann3) |
| v0 → v1 | Quy tắc 7: v0 chưa định nghĩa "một vật" cho vạch đứt — ann1 theo dõi từng đoạn sơn (8 track ở c02, mỗi đoạn `outside` khi ra khỏi khung), ann3 theo dõi cả vạch (2 track) → F1 lane c02 = 0.00. v1 chốt: một vạch đứt = một track, không `outside` khi từng đoạn sơn ra khỏi khung | chưa gửi (không có link form) | lane | 8 track ở c02_ann1 gộp thành 2 |
| v0 → v1 | Quy tắc 8: gán mọi biển ≥ 12×12 px kể cả ở xa (c02: ann1 1 biển, ann3 8 biển) | chưa gửi (không có link form) | traffic_sign | c02 (ann1 / ann3 kiểm lại) |
| v0 → v1 | Quy tắc 9: không để `unknown` khi nhìn được (kappa sign_group 0.04, màu đèn 0.01 ở c05) | chưa gửi (không có link form) | traffic_sign, traffic_light | thuộc tính của c05 ann1, ann3 |
| v0 → v1 | Quy tắc 10: biển tên đường / số hẻm / quảng cáo không gán; biển chỉ hướng và bảng LED → `guide` | chưa gửi (không có link form) | traffic_sign | c07, c08 |
| v0 → v1 | Quy tắc 11: `road_arrow` chỉ cho mũi tên sơn; xoá vạch đứt SAM3 gán nhầm | chưa gửi (không có link form) | road_arrow | c02_ann1 (2) và pre-label các clip |
