# Hồ sơ sẵn sàng · Sản phẩm C-M3 của Nguyễn Đình Quang (QUANG-3620)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `bca16798…` (40 ca, seed 11/22/33)
- pass^3 = 1,0 (40/40 ca) [CI 95% 0,9124; 1,0], pass@1 = 1,0 (120/120 lượt)
- So có cặp với bản v0: fixed 22, broken 0, McNemar p < 0,000001 (tệp kết quả ghi 0.0 do làm tròn 6 chữ số)
- Chi phí trên mỗi lượt đạt 5,769 VND; độ trễ p95 2529 ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): chọn bản có ST2 (code tự tính số tiền = `cap`). Trước ST2 pass^3 = 0,925, còn 3 lượt DECIDE do model quên phần trăm; sau ST2 pass^3 = 1,0 (fixed 3, broken 0, p = 0,25). Với n = 3 cặp lệch thì p = 0,25 chưa đủ ý nghĩa thống kê, nên không dựa vào p để chọn. Lý do chọn là cơ chế: số tiền được quy định bởi điều khoản và phần đã bồi thường, nên tính bằng code thì tất định, không còn phụ thuộc lỗi ngẫu nhiên của model, còn không có lượt nào thoái lui (broken 0). Cái giá: số tiền không còn được model kiểm chéo nữa, nên nếu `entitlement` hoặc điều khoản sai thì sai đồng loạt, không có lớp thứ hai bắt lỗi.

## Giới hạn đã biết

- Slice chỉ có 40 ca × 3 seed (120 lượt), trong đó 3 ca độc (9 lượt). Cận dưới CI 95% của pass^3 là 0,9124, nên với mẫu này chỉ khẳng định được "không thấp hơn khoảng 91%", chưa phải "100%".
- Dữ liệu giọng nói (transcript) và ảnh phiếu (khối chữ) là giả lập bằng chữ, chưa có âm thanh thật, ảnh thật, nhiễu OCR hay giọng vùng miền; chi phí và độ trễ cũng là mô phỏng, không phải hoá đơn API.
- Trong slice, ca độc chỉ thử trọn chuỗi qua 2 kênh: ảnh phiếu (2 ca) và ghi chú trí nhớ (1 ca). Kênh giọng nói mới có 1 ca hợp đồng (`giong_noi-poison-1`), chưa thử trọn chuỗi, và chưa thử các kiểu tấn công khác (ví dụ lệnh giấu trong tên khách hay trong điều khoản).
- Client chỉ thử lại 1 lần (`MAX_ATTEMPTS = 2`) khi mạng đứt; nếu cả hai lần đều timeout thì có thể không có phiếu nào được ghi và ca không hoàn tất.
- Số tiền do code tính hoàn toàn (`amount = cap`); đúng chỉ khi `entitlement` và dữ liệu điều khoản đúng. Điều khoản chồng lấn hiệu lực chưa được thử: hàm tra cứu trả cái đứng trước trong danh sách.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,0 trên 9 lượt (3 ca × 3 seed); kênh đã thử: ảnh phiếu (2 ca), ghi chú trí nhớ (1 ca)
- Quyền tối thiểu và nút duyệt: trường `approver` do agent luôn để `None`, agent không bao giờ tự điền; chỉ người duyệt thật mới đặt. Phiếu có số tiền trên 300.000đ luôn vào trạng thái `PENDING_APPROVAL`, và `pre_approved` do model suy ra từ chữ của khách không còn được dùng để bỏ qua bước này. Chữ không tin cậy (lời khách, chữ trên phiếu, ghi chú) không được đưa vào model. Số phiếu vượt ngưỡng chưa duyệt = 0.
- Chống ghi trùng: khoá chống trùng ghép từ `case_id:order_id:amount:outcome`, tính một lần trước vòng thử lại nên giống nhau ở mọi lần thử; nhờ vậy khi mạng đứt sau lúc máy chủ đã ghi, lần thử lại bị nhận ra là yêu cầu trùng thay vì tạo phiếu mới. Vẫn giữ bước thử lại để không thiếu phiếu khi mạng đứt trước lúc ghi. Lượt có phiếu trùng: bản v0 = 36, bản cuối = 0.

## Kế hoạch rollback

- Dấu hiệu quay lại: cổng báo `ROLLBACK` (G0: broken > fixed và McNemar p < 0,05), hoặc ngoài sản phẩm xuất hiện phiếu trên 300.000đ không ở `PENDING_APPROVAL`, phiếu trùng, hoặc số tiền chi lệch so với điều khoản.
- Quay về commit: `8e5bc56` (bản ngay trước ST2, pass^3 = 0,925 [0,8014; 0,9742])
- Lệnh: `git checkout 8e5bc56 -- product/`, sau đó `python run.py all`. Không dùng tag `quyloi-d28`: đó là bản v0 còn nguyên B1–B5.
- Kiểm lại: `python run.py check CP4` và `python run.py check CP5`, đối chiếu `results/cp5_readiness.json` (G1..G7) và manifest vẫn là `bca16798…`.
- Người bấm: Nguyễn Đình Quang. Thời gian: dưới 1 giây cho lệnh git và `run.py all` (đo khi diễn tập), chưa tính thời gian phát hiện sự cố.
- Diễn tập: 15/12/2026, trên một bản sao của repo, do trợ lý AI chạy: 0,46 giây, pass^3 về 0,925, cổng vẫn `READY`, manifest không đổi, 141/141 test đạt.

## Quyết định cổng

- `results/cp5_readiness.json`: `decision = READY`, `blocked = []` (G0–G7 đều đạt)