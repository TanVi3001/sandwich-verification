# Mẫu mời reviewer độc lập

## Tin nhắn mời

Chào anh/chị,

Em đang thực hiện nghiên cứu về khả năng kiểm chứng các trường hợp nghi vấn sandwich trên Ethereum bằng replay giao dịch và đối chứng trạng thái. Em cần hai người đánh giá độc lập một số hồ sơ giao dịch đã được ẩn danh, theo cùng một biểu mẫu và tiêu chí viết sẵn.

Trong giai đoạn đánh giá ban đầu, mỗi reviewer sẽ nhận một gói riêng, không có mã liên kết giữa hai gói và không được xem kết quả replay, giả thuyết vai trò front/victim/back, hay đánh giá của người còn lại. Anh/chị chỉ cần đánh giá bằng chứng trong gói theo protocol và ghi mức độ chắc chắn; nếu bằng chứng thiếu thì có thể chọn “không đủ thông tin”. Sau khi cả hai biểu mẫu được khóa, nhóm nghiên cứu mới đối chiếu bất đồng.

Anh/chị có thể tham gia với tư cách reviewer độc lập không? Nếu đồng ý, em sẽ gửi riêng gói đánh giá và hướng dẫn. Em không yêu cầu anh/chị cung cấp dữ liệu cá nhân nhạy cảm; em chỉ cần ghi mã reviewer, thời điểm hoàn thành và checksum của biểu mẫu để lưu quy trình nghiên cứu. Thời hạn và số lượng hồ sơ sẽ được thống nhất trước khi gửi.

Cảm ơn anh/chị.

## Khi gửi gói

1. Gửi mỗi reviewer một thư mục riêng; không gửi custodian key hoặc mapping giữa blind ID và case ID.
2. Không gửi replay, counterfactual, economics hoặc nonce-dependency outputs trước khi hai reviewer khóa đánh giá ban đầu.
3. Ghi nhận reviewer ID, timestamp UTC, protocol version và checksum của file trả về.
4. Giữ nguyên biểu mẫu gốc; không chỉnh nhãn hay hợp nhất bất đồng trước khi cả hai bản được nhận.
5. Nếu chỉ có một người nhận lời, ghi trạng thái một reviewer và giữ nhãn double-blind là **PENDING**.

Đây là mẫu để người nghiên cứu tự gửi. Không có thư nào được gửi tự động từ repo.
