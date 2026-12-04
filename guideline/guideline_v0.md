# Guideline v0 — teamA · Road v2.0 · (BẢN NHÁP — nhóm kiểm và sửa)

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

## 3. Vùng không gán
| Clip | Vùng | Ghi chú |
|---|---|---|
| c01 | Dải chữ ở đáy hình (ngày giờ, **toạ độ GPS**, tốc độ, VIETMAP G39) | Che GPS khi đưa ảnh ra ngoài nhóm |
| c02 | Ngày giờ góc dưới trái; nắp capo tím và phản chiếu trên kính ở đáy hình | |
| c08, c10 | Chữ "DVK JOURNEY" ở giữa phía dưới | Vạch nằm dưới chữ vẫn gán phần nhìn thấy |
| Mọi clip | Nắp capo, vết bẩn hoặc phản chiếu trên kính | |

## 4. Ca còn chưa rõ (chuyển sang edge_cases.csv)
- Vạch mờ ở c02: mờ đến mức nào thì không gán?
- Biển ở xa hoặc bảng điện tử chỉ đường (c08): có tính là `traffic_sign`, và thuộc nhóm nào?
- Đèn đếm ngược hoặc đèn bị lóa ban đêm (c06): gán `color` gì?
- Hẻm không có mép rõ (c07): ranh giới `drivable` dừng ở đâu khi có xe máy đỗ hai bên?
- Mũi tên bị xe che một phần: còn gán `direction` được không?
