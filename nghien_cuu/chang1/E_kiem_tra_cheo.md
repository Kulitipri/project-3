# Kiểm tra chéo trên số lịch sử

Trước khi mở cột độ trễ tôi chốt phép kiểm mô tả sau. Tôi sẽ kiểm tra giả thuyết rằng F1 nghiêm ngặt vẫn tăng trung bình so với không hỏi nhưng có thể giảm ở một số ô. Tôi lấy toàn bộ 16 cặp luật hiếm của bước 25 trong bảng chấm cũ, tính số chuỗi bắt muộn bằng số bất thường trừ số bỏ sót rồi nhân với tỉ lệ muộn, kiểm số nguyên và chuyển đúng số đó thành bỏ sót. Tôi giữ mọi báo nhầm. Tôi báo trung bình đều các ô và số ô tăng, không sử dụng các giá trị này cho cấu hình mới.

[Phép tính đã chạy](check25.log) bằng [bản vá](check25.patch) cho F1 trung bình 0,672681 khi không hỏi, 0,957330 khi nhận cả báo muộn và 0,925959 khi coi báo muộn là bỏ sót. Chỉ 12/16 ô còn tăng so với không hỏi. Ba ô giảm thuộc Liberty và một ô thuộc Thunderbird. Các con số này thay thế phép thế giả định tỉ lệ muộn vào F1 trung bình ở phần A. Đây là tính lại từ số đếm từng ô trong `outputs/results/hpc4/hybrid.csv`, chưa phát lại log. Tôi không thay đổi cấu hình dựa trên kết quả này.
