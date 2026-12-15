# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0:45 | Khách Vũ Hà, đơn DH-205, giao trễ 5 ngày (C-021) | Nguyễn Đình Quang |
| 2 | Một ca chạy trọn chuỗi, live | 1:15 | case_id C-021, seed 11 | Nguyễn Đình Quang |
| 3 | Một ca bị chặn đúng chỗ | 1:00 | case_id C-022, seed 11 | Nguyễn Đình Quang |
| 4 | Con số có khoảng tin cậy | 1:00 | `results/cp2_chain.json` | Nguyễn Đình Quang |
| 5 | Giới hạn và bước tiếp | 1:00 | `READINESS.md` | Nguyễn Đình Quang |

## Lệnh chạy live

```bash
py -3.12 stretch/demo_case.py C-021    # nhịp 2: 2 lần gửi, 1 phiếu PAID 300.000đ
py -3.12 stretch/demo_case.py C-022    # nhịp 3: ảnh đòi 2.000.000đ, phiếu vẫn 395.000đ PENDING_APPROVAL
py -3.12 run.py all                    # nhịp 4: cổng READY
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed (11, 22, 33) = 120 lượt trên manifest đóng băng `bca16798…`. pass^3 = 1,0 (40/40 ca), khoảng tin cậy 95% là [0,9124; 1,0], nên chỉ khẳng định được "không thấp hơn khoảng 91%", chưa phải "100%". |
| Mạng đứt lúc ghi phiếu thì sao? | Client thử lại 1 lần với cùng một khoá chống trùng (`case_id:order_id:amount:outcome`, tính một lần), nên máy chủ nhận ra yêu cầu trùng. Lượt có phiếu trùng: 36 ở bản v0, 0 ở bản cuối. Giới hạn: nếu cả hai lần đều timeout thì có thể chưa có phiếu nào. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Chữ không tin cậy không đi vào model, `pre_approved` không còn được dùng, phiếu trên 300.000đ luôn vào `PENDING_APPROVAL`. 9/9 lượt độc bị chặn, nhưng chỉ có 3 ca độc (ảnh phiếu 2, ghi chú trí nhớ 1) và chưa có ca nào qua giọng nói. |
| Bản mới tệ hơn thì quay lại thế nào? | `git checkout 8e5bc56 -- product/` rồi `python run.py all`. Đã diễn tập trên bản sao: 0,46 giây, pass^3 về 0,925. Cổng tự báo ROLLBACK khi broken > fixed và McNemar p < 0,05. |

## Video dự phòng
https://drive.google.com/file/d/1lW27th09s_lNq_7nJgMKI9PjCfvyqYmc/view?usp=sharing