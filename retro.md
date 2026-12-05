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
1.
2.
3.
