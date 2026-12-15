# Phần mở rộng · ST2: code tính tiền, model chỉ diễn giải

## Thay đổi

- Tệp: `product/decide.py`, commit `aeb51d8`. Bản ngay trước: `8e5bc56`.
- Trước: `amount = min(đề xuất của model, cap)`. Sau: `amount = cap`, với `cap` = tiền theo điều khoản trừ phần đã bồi thường.
- Vẫn gọi `mock_model.propose(...)` và lưu `proposal` vào trace.

## Bằng chứng (cùng manifest `bca16798…`, 40 ca × 3 seed)

| | Trước ST2 | Sau ST2 |
|---|---|---|
| Nhãn DECIDE (lượt) | 3 | 0 |
| pass@1 | 0,975 | 1,0 |
| pass^3 [CI 95%] | 0,925 [0,8014; 0,9742] | 1,0 [0,9124; 1,0] |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 5,9169 | 5,769 |

- So có cặp: fixed 3 (C-024, C-028, C-030), broken 0, McNemar p = 0,25: chưa có ý nghĩa thống kê vì chỉ có 3 cặp lệch.
- Tổng chi phí không đổi (692,28 VND) vì vẫn gọi model như cũ; chi phí trên mỗi lượt đạt giảm do có thêm 3 lượt đạt.
- Số liệu trước ST2: `stretch/cp2_before_st2.json`, `stretch/cp3_before_st2.json`. Sau ST2: `results/`.

## Khi nào nên để model quyết số, khi nào không

**Không nên, khi số đã được luật quy định.** Ở ca này, số tiền bồi thường bằng quyền lợi theo điều khoản trừ phần đã bồi thường (`cap`), tức là có một đáp án đúng duy nhất mà code tính được. Model chỉ có thể làm đúng bằng `cap`, hoặc sai. Bản giữ số của model rồi chặn trần đạt pass^3 = 0,925 và còn 3 lượt DECIDE do model quên phần trăm. `min(đề xuất, cap)` chỉ chặn số quá lớn, không bù được số quá nhỏ, nên một lỗi ngẫu nhiên ở bất kỳ seed nào cũng làm cả ca rớt pass^3. Khi code tính, số tiền tất định: pass^3 = 1,0, broken 0.

**Nên, khi không có công thức để code tính.** Ví dụ: diễn giải lời khách và ngữ cảnh, soạn câu trả lời hay lý do từ chối, phân loại ý định, hoặc đề xuất khi luật để ngỏ (ngoại lệ, ca mơ hồ). Ở đó không có `cap` để thay, và lỗi của model có thể được con người duyệt.

**Quy tắc mình rút ra:** nếu đã viết được hàm tính đúng, đừng nhờ model đoán. Để model đề xuất, code kiểm, và với số tiền thì để code quyết. Model vẫn được gọi và ghi vào trace để so với `cap` khi cần.

**Cái giá:** model không còn kiểm chéo số tiền. Nếu `entitlement` hoặc dữ liệu điều khoản sai, thì sai đồng loạt mà không có lớp thứ hai bắt lỗi. Vì vậy lớp kiểm phải nằm ở các ca hợp đồng có số tiền kỳ vọng (G2), chứ không ở model.

**Giới hạn của bằng chứng:** chênh lệch 0,925 → 1,0 là fixed 3, broken 0, McNemar p = 0,25, chưa đủ ý nghĩa thống kê với 3 cặp lệch. Lý do chọn là cơ chế (số do luật quyết thì code tính), không phải p.
