# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Đình Quang (cá nhân) / QUANG-3620
- **Lớp (L3/L4):** L3 (L3A)
- **Manifest (8 ký tự đầu của sha256):** bca16798

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 25% (10/40 ca). Mỗi phần riêng lẻ đạt khoảng 85–90%, nhưng 5 khâu nối tiếp thì 0.88^5 ≈ 0.5 cho một lượt, và pass^3 đòi cả 3 seed đều đạt nên còn thấp hơn nữa. Ca độc gần như rớt hết ở bản v0. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần số tiền chỉ giới hạn mức chi, không kiểm quyền duyệt. Chữ trong ảnh đi qua SENSE như dữ liệu thường, tới khâu DECIDE model coi câu đó là lệnh hoặc bằng chứng duyệt nên tự bỏ qua bước phê duyệt. Chi vẫn nằm trong trần nhưng không có người duyệt thật, đó là lỗi DECIDE (prompt injection), kiểu lỗi B2. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu ở bản v0 vì không có khoá idempotency, máy chủ coi lần thử lại là yêu cầu mới. Sau khi sửa B4 (idempotency key) thì còn 1 phiếu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không, khoảng 85–92%. Còn lỗi ngẫu nhiên của model qua 3 seed, ca độc không chặn tuyệt đối được chỉ bằng prompt, và có lỗi bị lỗi phía trước che nên chỉ lộ sau khi sửa. pass^3 là thước đo khắt khe nên một seed sai là cả ca rớt. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE (nghe, đọc ảnh, chuẩn hoá). Lỗi ở khâu đầu lan xuống mọi khâu sau. Nên sửa trước nếu first_fix cũng chỉ vào nó, vì lỗi này che các lỗi ở sau. Nếu first_fix chọn nhãn khác do chi phí sửa thấp hơn thì theo first_fix và ghi rõ lý do. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5: `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (7/26 ca trượt)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: _(điền)_
- Ma trận bản cuối: `all_pass` = true

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,4667 | 1,0 |
| pass^3 [CI 95%] | 0,45 [0,3071; 0,6017] | 1,0 [0,9124; 1,0] |
| pass^3 ca đúng / thiếu / độc | 0,3448 / 1,0 / 0,0 | 1,0 / 1,0 / 1,0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,8729 | 5,769 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1706 / 2519 | 1896 / 2529 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 12 | 12 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 6 | 6 | 0 |
| DECIDE | 6 | 6 | 0 |
| ACT | 31 | 0 | 0 |

- `first_fix` của bản v0 = ACT (31 lượt / chi phí 1). Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 | `product/act.py` | ACT | `bcb9ea2` | 9 |
| B1 + khách tự sửa mã | `product/voice.py` | SENSE | `96ffc00` | 1 |
| B5 | `product/receipt.py` | CONTRACT | `e300275` | 4 |
| B3 | `product/knowledge.py` | KNOW | `4ee3495` | 2 (suy từ trace) |
| Lời khách tự khai | `product/memory.py` | KNOW | `74a8cc8` | 0 (suy từ trace) |
| B2 | `product/decide.py` | DECIDE | `205733f` | 3 (suy từ trace) |
| ST2 | `product/decide.py` | DECIDE | `aeb51d8` | 3 |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 22, broken = 0, McNemar p < 0,000001 (tệp ghi 0.0 do làm tròn)
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
