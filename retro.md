# Retro — teamA · Lab Day 20

Mỗi người tự viết 3 câu của mình (bài cá nhân). Phần "Gợi ý từ số liệu nhóm" chỉ để tham khảo, viết lại theo trải nghiệm của mình, không chép nguyên.

## Câu hỏi
1. Chỉ số nào làm nhóm bất ngờ nhất, vì sao?
2. Quy tắc nào trong guideline thay đổi nhiều nhất từ v0 sang v1?
3. Nếu thu thập lại dữ liệu, nhóm sẽ thay đổi gì (nguồn, loại cảnh, cách chọn overlap clip)?

## Gợi ý từ số liệu nhóm
1. **Chỉ số bất ngờ:**
   - F1 `drivable` v0 chỉ 0.33 ở cả c02 và c05, dù đây tưởng là lớp dễ nhất: một người vẽ cả mặt đường, một người chỉ vẽ làn xe mình (`iaa_report.md`).
   - F1 `traffic_sign` ở c02 chỉ 0.04: số biển mỗi người gán là 1, 37 và 65 hình.
   - Ngược lại, khi vạch đã ghép được thì lệch chỉ 2–3 px và kappa loại / màu vạch = 1.00: bất đồng nằm ở cách chia track, không ở vị trí.
   - ID switch đèn ở c05 = 44 một phần do vẽ bằng Shape thay vì Track.
2. **Quy tắc thay đổi nhiều nhất:**
   - Quy tắc 7 (một vạch đứt = một track, không `outside` khi từng đoạn sơn ra khỏi khung): v0 chưa định nghĩa "một vật" cho vạch đứt; sau khi sửa, F1 `lane` so với team-gold của ann1 tăng 0.00 → 0.76 (c02), 0.65 → 0.93 (c05).
   - Hoặc quy tắc 6 (`drivable` = cả mặt đường cùng chiều, vẽ qua xe).
3. **Nếu thu thập lại:**
   - Chọn video có giấy phép Creative Commons rõ ràng và ghi đủ link ngay từ đầu (thiếu nguồn 4 clip làm memo phải Hold).
   - Tránh video có watermark / chữ in đáy hình (c08, c10) và dashcam có GPS (c01).
   - Overlap clip: chọn clip khó nhưng ít biển nhỏ ở rất xa, và thống nhất cách vẽ (Track, không Shape) trước khi gán.
   - Pre-label: SAM3 giữ ID tốt nhưng nhầm vạch đứt thành `road_arrow` — nên kiểm thử trên 1 clip trước khi chạy cả 10 clip.

---

## Nguyễn Mạnh Đức
1. F1 `drivable` chỉ 0.33, dù tưởng đây là lớp dễ nhất. Hoặc biển ở c02 chỉ 0.04.
2. Quy tắc 7, vạch đứt là một track. Nó làm F1 `lane` của ann1 so với gold tăng 0.00 → 0.76.
3. Chọn video có giấy phép CC rõ ràng ngay từ đầu, và chọn overlap clip ít vật nhỏ ở xa.

## Chu Việt Hùng
1. Kappa màu đèn ở c05 chỉ đạt -0.23 làm tôi bất ngờ nhất, dù khung cảnh có đèn ban ngày khá rõ nhưng cách đọc/gán màu và để unknown khiến kết quả lệch hẳn giữa các người gán.
2. Quy tắc 9 thay đổi rõ nhất: v1 bắt điền thuộc tính khi nhìn rõ thay vì để unknown tràn lan như v0, giúp giảm hẳn mâu thuẫn nhóm thuộc tính.
3. Nếu thu thập lại, tôi sẽ ưu tiên chọn các clip ít xe cộ che khuất nặng và ít cảnh giao lộ phức tạp làm overlap clip, đồng thời quy định rõ cách xử lý vật thể bị che tạm thời ngay từ đầu để tránh mở track lung tung.

## Bùi Công Đạt
1. F1 `traffic_sign` ở c02 chỉ 0.04 làm tôi bất ngờ nhất. Mỗi người gán số biển rất khác nhau vì v0 chưa nói rõ có gán biển nhỏ, ở xa hay không.
2. Quy tắc 7 thay đổi rõ nhất: v1 quy định một vạch đứt là một track. F1 `lane` của ann1 so với gold tăng từ 0.00 lên 0.76 ở c02 và từ 0.65 lên 0.93 ở c05.
3. Nếu thu thập lại, tôi sẽ ghi nguồn và giấy phép từng clip ngay khi chọn dữ liệu; đồng thời thống nhất cách xử lý biển nhỏ, vạch đứt và cách dùng Track trước khi gán overlap.

## Ngọ Đức Trinh
1. Bất ngờ nhất là `lane`: F1 trung bình chỉ 0.23 (c02) và 0.32 (c05), ID switch 14 ở c02, nhưng khi vạch đã ghép được thì chỉ lệch 2–3 px và kappa loại / màu vạch đều 1.00. Tức là cả nhóm vẽ vạch rất trùng nhau, chỉ khác nhau ở cách chia track (mỗi đoạn sơn một track hay cả vạch đứt một track), chứ không phải vẽ sai vị trí.
2. Quy tắc 6 về `drivable` thay đổi nhiều nhất : ở v0, ann1 và ann2 khớp hoàn toàn (F1 1.00) nhưng ann3 chỉ vẽ làn xe mình nên F1 với cả hai người đều 0.00, kéo trung bình xuống 0.33 ở cả c02 và c05. V1 chốt `drivable` là cả mặt đường cùng chiều và vẽ qua xe.
3. Nếu thu thập lại, nhóm nên loại sớm video có watermark hoặc chữ in ở đáy hình (c08, c10) và dashcam in GPS (c01)
## Đặng Hoàng Gia
1. Từ góc nhìn Guideline owner, tôi bất ngờ nhất ở sự chênh lệch giữa **độ khớp vị trí** và **lỗi chia track / thuộc tính** trong `iaa_report.md`: ở v0, vạch `lane` khi ghép được chỉ lệch **2.0–2.8 px** và kappa kiểu/màu vạch đạt **1.00**, nhưng ở c05 lại có tới **44 ID switch đèn** (flicker 6/10/1) và kappa `sign_group` chỉ **0.00 (c02) / 0.25 (c05)**, màu đèn **0.23**. Nguyên nhân không nằm ở việc vẽ lệch mà do v0 chưa khóa thao tác vẽ **Track** (vẫn có bản vẽ bằng Shape rời) và cho phép để quá nhiều giá trị `unknown`.
2. Quy tắc thay đổi nhiều nhất với phần tôi quản lý (`changelog.md`) là **Quy tắc 7** (chốt một vạch đứt = 1 track liên tục, không đặt `outside` khi từng đoạn sơn ra khỏi khung) đi kèm **Quy tắc 11** (chỉ gán `road_arrow` cho mũi tên thật, xóa toàn bộ vạch đứt bị SAM3 gán nhầm — riêng 2 clip `c09`, `c10` tôi làm có tới **20** và **29** track `road_arrow` giả từ SAM3). Nhờ Quy tắc 7, F1 `lane` của `ann1` so với gold tăng từ **0.00 → 0.76 (c02)** và **0.65 → 0.93 (c05)**.
3. Nếu thu thập lại: (a) điền đủ `source_type`, link/giấy phép ngay từ đầu để tránh bị `Hold` do lỗi `QCD-25` (như 4 clip `c03, c04, c09, c10` ở `decision.md`), đồng thời tránh clip bị watermark đáy hình (`c08, c10` có chữ "DVK JOURNEY" từng khiến bộ lọc đáy `> 0.88 H` của `prelabel_sam3.py` loại nhầm mũi tên thật ở `c10`); (b) chuẩn hóa đúng 20 file `teamA_cXX_001..020.jpg` ngay từ Task 0 để không bị lẫn hai bộ file như ở `c09, c10`; (c) thống nhất bắt buộc dùng **Track** và ngưỡng kích thước biển (`≥ 12×12 px`) trong `guideline_v0` trước khi gán overlap, và test SAM3 trên 1 clip mẫu trước khi chạy cả 10 clip.
