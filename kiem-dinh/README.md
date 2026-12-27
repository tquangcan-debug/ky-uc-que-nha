# Ban kiểm tra video

Mỗi tập phải có phiếu `tap-N.md` với kết luận ĐẠT thì mới được tải lên YouTube.

## Cách chấm
1. `python3 kiem-dinh/soi_khung.py <thư mục tap-N> <thư mục ra>` rồi xem hết các bảng khung hình, phóng to chỗ nghi ngờ.
2. Đối chiếu từng cảnh với lời kể trong `script.json`.
3. Chấm trên 100 điểm, đứng ở vị trí người xem:

| Mục | Điểm |
|---|---|
| 3 giây đầu có giữ chân, câu móc rõ | 25 |
| Hình chân thực, đúng thời kỳ, đúng Việt Nam | 35 |
| Hình khớp lời kể, nhân vật nhất quán | 25 |
| Cảm xúc, nhịp kể, câu kết | 15 |

Âm thanh đo riêng: độ to từ -16 đến -13 LUFS. Ban chưa nghe được giọng đọc nên không chấm điểm giọng.

**ĐẠT** khi từ 80 điểm và không có lỗi nặng nào.

## Lỗi nặng (có một lỗi là không đạt)
- Người thừa hoặc thiếu tay chân, bàn tay hay mặt biến dạng, người bị cắt đôi, vật xuyên qua người.
- Đồ vật tự hiện, tự biến mất, bay lơ lửng.
- Chữ giả đọc được trên biển hiệu, hoặc chữ móc che mặt nhân vật chính.
- Vật chính của câu chuyện sai, hoặc hình nói ngược lời kể.
- Đồ hiện đại hay cảnh nước ngoài lộ rõ trong chuyện ngày xưa.
- Một khung hình bị chia thành nhiều ô.

## Phiếu
Cần đúng một dòng `KẾT LUẬN:` và một dòng `MÃ VIDEO:` (SHA-256 của `youtube.mp4`). Video dựng lại có mã khác nên phải chấm lại; `cong.py` chặn nếu mã không khớp.
