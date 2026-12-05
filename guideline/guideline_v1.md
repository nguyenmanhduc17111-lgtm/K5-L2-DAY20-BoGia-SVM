# Guideline v1 — teamA · Road v2.0

Sửa từ v0 sau lần đo đồng thuận thử (ann1–ann3, c02 và c05). Các quy tắc mới ở **mục 2b**; thay đổi ghi trong `changelog.md`. Người chốt: Đặng Hoàng Gia (guideline owner).

Dữ liệu: 10 clip × 20 frame (5 fps, 1280×720). Overlap clip: **c02** (giao lộ không đèn, vạch mờ, nhiều xe máy che) và **c05** (giao lộ có đèn, ban ngày).

## 1. Lớp đã chọn và lý do
Số clip ước lượng từ contact sheet: **nhóm đếm lại khi gán thử** rồi sửa.

| Lớp | Hình vẽ | Thuộc tính bắt buộc | Lý do (số clip có lớp) |
|---|---|---|---|
| `drivable` | polygon | — | 10/10 clip; là lớp duy nhất dùng được ở hẻm / vạch mờ (c02, c07, c09) |
| `lane` | polyline | `type` (đứt / liền), `color` (trắng / vàng), `occluded` | ~8/10 clip (c01, c03, c04, c05, c08, c09, c10; c02 mờ) |
| `traffic_sign` | box | `sign_group` (cấm / nguy hiểm / hiệu lệnh / chỉ dẫn / phụ), `occluded` | ~5/10 clip (c03, c04, c06, c08, c10) |
| `traffic_light` | box | `color` (đỏ / vàng / xanh / tắt / không rõ), `occluded` | ~3/10 clip (c03, c05, c06); có trong overlap c05 |
| `road_arrow` | polygon | `direction` (thẳng / trái / phải / kết hợp) | ~3/10 clip (c08, c09, c10) |

Không gán trong v0: `road_curb`, `crosswalk`, `stop_line`, `road_text` (xuất hiện ít hoặc quá mờ trong 10 clip).
Không bao giờ gán: xe, người. Khi chúng che phần tử đường → bật `occluded` cho phần tử đó.

## 2. Năm quy tắc cho video
1. **Giữ ID:** một vật vật lý = một track suốt clip. Không gộp hai vạch / hai biển vào một ID.
2. **Bị che:** vật bị xe / người che **≤ 5 frame liên tiếp** (≤ 1 s) rồi hiện lại đúng vị trí dự kiến → giữ ID cũ, các frame bị che bật `occluded`. Che **> 5 frame** hoặc không chắc là cùng vật → mở track mới và ghi edge-case log.
3. **Kết thúc track:** khi vật ra khỏi khung hình, hoặc phần thấy được < 20% → đặt `outside` từ frame đó.
4. **Mở track mới:** khi vật mới xuất hiện và đủ kích thước tối thiểu: box ≥ **12×12 px**; vạch thấy được ≥ **40 px** chiều dài.
5. **Thuộc tính theo thời gian:** chỉ đổi thuộc tính tại **frame đầu tiên** thay đổi thật (ví dụ đèn chuyển màu). Không được đổi qua lại giữa hai frame liền nhau. Đèn nhìn không rõ màu → `không rõ`, giữ nguyên tới khi rõ.

Cách vẽ: vẽ ở keyframe (khoảng 5 frame một lần) và để CVAT nội suy; chỉ sửa frame lệch > 5 px.

## 2b. Quy tắc bổ sung trong v1
Lý do: đo thử ann1–ann3 cho F1 `drivable` = 0.00 (c02, c05), F1 `lane` = 0.00 (c02), F1 `traffic_sign` = 0.03 (c02), kappa `sign_group` 0.04 và kappa màu đèn 0.01 (c05).

6. **`drivable` = toàn bộ mặt đường mà xe đang đi được phép chạy cùng chiều**, từ mép đường / bó vỉa bên này đến mép bên kia hoặc tới dải phân cách cứng. **Không** chỉ vẽ làn của xe mình. Không tính vỉa hè, dải cây, làn ngược chiều bên kia dải phân cách. Đường không có dải phân cách (hẻm, phố nhỏ) → cả mặt đường. Phần mặt đường bị xe che **vẫn tính** là `drivable` (vẽ qua xe, không cắt vòng quanh xe).
7. **Một vạch đứt = một track `lane`** (cả đường vạch là một vật, không phải từng đoạn sơn): vẽ một polyline trải theo phần vạch đang nhìn thấy, từ đoạn xa nhất tới đoạn gần nhất, nối qua các khoảng trống, `type = dashed`. Khi một đoạn sơn trôi ra khỏi khung, **không** đặt `outside` vì vạch vẫn còn trong hình. Track chỉ `outside` khi cả vạch biến mất (hết vạch ở giao lộ, chuyển làn, hoặc bị che > 5 frame theo quy tắc 2). Mở track mới chỉ khi là vạch khác (ranh giới làn khác).
8. **Biển nhỏ / ở xa:** gán mọi biển giao thông đạt kích thước tối thiểu box ≥ 12×12 px (quy tắc 4), kể cả biển ở xa. Biển chưa đủ 12×12 thì mở track từ frame đầu tiên đạt kích thước.
9. **Không để `unknown` khi nhìn được:** `sign_group`, `direction`, màu đèn phải điền nếu nhìn rõ trên ảnh. `unknown` chỉ dùng khi vật bị che, lóa, mờ hoặc quá nhỏ để nhận ra. Thuộc tính không đổi theo thời gian (`sign_group`, `direction`, `type`, `color` của vạch) điền một lần cho cả track.
10. **Không phải `traffic_sign`:** biển tên đường, số nhà, số hẻm; bảng quảng cáo, biển hiệu cửa hàng; chữ in trên hình (watermark, ngày giờ). **Là `traffic_sign` (`guide`):** biển chỉ hướng / địa danh nền xanh trên giá hoặc cột cho người lái, kể cả bảng điện tử LED chỉ đường.
11. **`road_arrow` chỉ cho mũi tên sơn trên mặt đường** (có đầu mũi tên rõ). Đoạn vạch đứt ngắn **không** phải `road_arrow` (pre-label SAM3 hay nhầm chỗ này → xoá).

## 3. Vùng không gán
| Clip | Vùng | Ghi chú |
|---|---|---|
| c01 | Dải chữ ở đáy hình (ngày giờ, **toạ độ GPS**, tốc độ, VIETMAP G39) | Che GPS khi đưa ảnh ra ngoài nhóm |
| c02 | Ngày giờ góc dưới trái; nắp capo tím và phản chiếu trên kính ở đáy hình | |
| c08, c10 | Chữ "DVK JOURNEY" ở giữa phía dưới | Vạch nằm dưới chữ vẫn gán phần nhìn thấy |
| Mọi clip | Nắp capo, vết bẩn hoặc phản chiếu trên kính | |

## 4. Ca đã xử lý trong v1 / còn mở (xem edge_cases.csv)
- Vạch mờ ở c02: mờ đến mức nào thì không gán?
- ~~Biển ở xa hoặc bảng điện tử chỉ đường (c08)~~ → quy tắc 8 và 10.
- Đèn đếm ngược hoặc đèn bị lóa ban đêm (c06): gán `color` gì?
- ~~Hẻm không có mép rõ (c07)~~ → quy tắc 6: cả mặt hẻm, vẽ qua xe máy đỗ.
- Mũi tên bị xe che một phần: còn gán `direction` được không?
