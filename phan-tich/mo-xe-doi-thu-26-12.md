# Mổ xẻ đối thủ theo từng khung hình, 26/12/2026

Nguồn: 4 khung hình công khai, mô tả và bình luận của 12 video đối thủ (`bao-cao/soi/`), so với T27 và T30 của mình. Đây là so sánh bằng mắt trên mẫu nhỏ: khác biệt là thật, còn nguyên nhân tăng view là giả thuyết cần thử.

## Khác biệt chính
| | Kênh đang thắng | Ký Ức Quê Nhà |
|---|---|---|
| Khuôn mặt | Trung cảnh hai người, thấy rõ mặt, nhìn nhau, cười | Quay lưng, ở xa, có khung cụt đầu |
| Nhân vật | Góc Bếp Của Ngoại: cùng một bà, một cháu, một sân gạch ở mọi video | Đổi theo từng tập |
| Mỗi cảnh | Cháu làm một việc, bà chăm một cử chỉ và nói một câu | Phần lớn là tả cảnh |
| Chữ móc | 3-5 dòng to, gọi "7x 8x 9x" và tên đồ vật, chỉ ở cảnh đầu | Nhỏ, giữ suốt video |
| Bình luận | Kênh tự hỏi, tự trả lời dưới video | Chưa có bình luận nào |

## Vì sao mình không có khuôn mặt
Ba chỗ trong hệ thống cùng ép: `FACE_SAFE` (scripts/render.py), `image_score()` (scripts/pov.py) trừ điểm ảnh có mặt, và dòng style của từng kịch bản. Yêu cầu của Đại Ca là tránh cận mặt méo mó, không phải bỏ hết khuôn mặt.

## Phép thử
Chỉ đổi ở tập bà và cháu (3/1 12h, 7/1 12h), các tập khác giữ nguyên. Chấm lúc 5 ngày tuổi (12/1), so với 1/1 và 5/1 cùng khung 12h. Mẫu hai tập nên chỉ đủ để quyết định có thử tiếp hay không.
Kịch bản mẫu: `phan-tich/mau-ba-chau-chieu-bong.json`.

## Không làm theo
Miền Ký Ức 9x bị người xem nói làm lại video của Phạm Vinh. Mình chỉ học cách dựng, không lấy lại câu chuyện hay cảnh của kênh khác.
