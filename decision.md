# Memo quyết định

Nhóm: teamA   Guideline: v1   Ngày: 05/12/2026   Dữ liệu: 10 clip / 200 frame (2 camera hành trình người thân, 4 Creative Commons, 4 chưa ghi loại nguồn); gán nhãn 8 clip / 160 frame
Mẫu kiểm: 64 nhãn (≥ 60, `qc2_sheet.csv`, lọc tự động — Reviewer đang xác nhận) · lỗi nặng: 1 mã (QCD-25, 4 clip thiếu nguồn) · lỗi chính: 4/64 = 6.3% (QCV-21: 2, QCV-22: 2) · lỗi nhẹ: 18 nghi QCV-23, chưa xác nhận · lỗi dữ liệu (QCD): QCD-25 — 4 clip (c03, c04, c09, c10) thiếu `source_type` / nguồn
Đồng thuận (2 overlap clip): F1 v0 giữa 3 người: drivable 0.33, lane 0.23 (c02) / 0.32 (c05), traffic_sign 0.04 / 0.61, traffic_light 0.00 / 0.65 → v1 (ann1 so với team-gold): lane 0.00 → 0.76 (c02), 0.65 → 0.93 (c05); kappa sign_group 0.00 / 0.25 (v0), màu đèn 0.23 (c05, v0) → 0.22 (v1, chưa sửa); ID switch đèn c05: v0 tổng 3 cặp người 44, v1 ann1 so với gold 6 (hai số đo theo cách khác nhau)
Quyết định (đề xuất, Reviewer chốt): **Hold** — lý do: QCD-25 thiếu nguồn ở 4 clip (theo phiếu QC: thiếu thông tin → Hold đến khi bổ sung); mẫu QC mới lọc tự động, chưa xác nhận đủ; biển ở c02 và màu đèn ở c05 chưa sửa theo guideline v1 (quy tắc 8, 9).
Điều kiện chuyển sang Release: điền `source_type` / nguồn cho c03, c04, c09, c10; Reviewer xác nhận `qc2_sheet.csv` và lỗi chính < ngưỡng; sửa biển c02 và màu đèn c05 theo v1.
Rủi ro còn lại: team-gold c02, c05 chốt bằng đa số 2/3 bằng script, chưa duyệt từng hình; một bản gán overlap vẽ bằng Shape nên ID switch v0 bị đội lên; v1 chỉ có một bản gán lại nên chưa đo được đồng thuận giữa người ở v1; còn nhiều thuộc tính `unknown`.

Gán nhãn 8/10 clip; c04, c06 không gán trong buổi.
