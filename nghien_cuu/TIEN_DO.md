# Tiến độ tiếp quản tại commit 37af1a7

Tôi dùng bản sao thư mục bàn giao. Ngày 25/12/2026, tôi xác nhận Python 3.12.14 và drain3 0.9.11 trong môi trường riêng của dự án, tệp BGL.zip khớp MD5 4452953c470f2d95fcb32d5f6e733f7a. Trong bản sao mã, tôi chạy lại `python -m src.bgl_prepare --config configs/config_bgl.yaml` và hàm bgl_contents. Cả năm mảng thời gian, máy, mã mẫu, nhãn và nội dung đều giống hệt bản sẵn có. [Mốc chạy lại](chang5/moc.log) dùng `python -m nghien_cuu.chang5.00_tai_lap_moc` từ gốc. Cách gọi này tự đưa gốc kho vào đường dẫn tìm module.

## A. Kiểm toán

Tôi đã hoàn tất [bảng phản hồi](chang1/A_nhan_va_tuong_lai.md), [đối chứng và khoảng tin cậy](chang1/B_doi_chung.md), [thống kê và lỗi](chang1/C_thong_ke.md), [phép kiểm độc lập](chang1/c1d.log) và [tính lại bước 25](chang1/E_kiem_tra_cheo.md). Các bản vá tại chang1 chỉ phục vụ tái lập phân tích. Tệp log cũ được giữ nguyên. Kết quả đầy đủ nằm ở [72 cấu hình](chang1/c1a_tra_loi.csv). Xem [phản biện độc lập](chang1/D_phan_bien.md) trước khi dùng lại các kết luận ban đầu về đợt lỗi.

Tệp CHANG_0_MOI_TRUONG, danh sách tải, ghi chú 07 và N1 là hồ sơ của phiên trước. Mọi số của ba hệ thống ngoài BGL trong bước A chỉ dùng để kiểm toán kết quả đã công bố.

## B. Tài liệu

[Bảng so sánh và đoạn Related work](chang2/BANG_CONG_TRINH.md) liên kết nguồn và ghi chú của tám chủ đề. [Nhật ký vòng kiểm](VONG_KIEM.md) ghi các phát hiện làm đổi diễn giải và phạm vi hai vòng cuối. Mã và trọng số Photon đã được xác minh tại nguồn, chưa chạy đối chứng này. Phần 07b đánh giá lại tài liệu về gộp cảnh báo trong phiên này.

## C. Tính mới

[Bảng năm thành phần](chang3/TINH_MOI.md) phân biệt tiền lệ, chi tiết trong kho và giới hạn tuyên bố.

## D. Thiết kế

Tôi đã xét [chín cách và giữ ba](chang4/THIET_KE.md), rồi [khoá cách thứ nhất](chang4/KHOA.md) trước khi viết mã và đo. Mốc chính là 512 lượt tính cả hiệu chỉnh và chấm.

## E. Thử nghiệm và bàn giao

Tôi đã hoàn thành [báo cáo](BAO_CAO.md), [bản vá](chang5/01_ngan_sach.patch), [94 kiểm thử](chang5/kiem_thu.log) và [bảng kết quả](chang5/bgl/summary.csv) trên BGL. Ba hình mô tả [đáp án đúng](chang5/bgl/BGL_clean.png), [lỗi độc lập](chang5/bgl/BGL_iid.png) và [lỗi chung](chang5/bgl/BGL_common.png). [Bảng điều kiện](chang5/bgl/verdict.csv) cho thấy phương pháp mới trượt ở toàn hệ thống khi từng phiếu sai độc lập 5%. [Chẩn đoán sau thí nghiệm](chang5/CHAN_DOAN.md) ghi rõ bằng chứng về việc hết lượt và giới hạn suy luận. Mốc 768 chỉ dùng để thăm dò.

Tôi đã chuẩn bị [lệnh chấm cuối](chang5/CHAY_LAI.md) cho ba khối chưa chấm, giữ nguyên trần 512. Tôi chỉ kiểm luồng lệnh chấm bằng dữ liệu nhân tạo và chưa chạy trên ba khối thật. Tôi không sửa mã nguồn trong kho và không tạo commit.

## F. Hoàn thành vòng phân bổ và chấm cuối

Tôi đã [khoá thiết kế bổ sung](chang6/KHOA.md), chạy lại BGL và chấm ba khối Liberty 52, Spirit 53, Thunderbird 41. Tôi giữ nguyên cấu hình và toàn bộ khối. [Kết quả cuối](chang6/KET_QUA.md) ghi 5/12 phép kiểm chính đạt. [Bản vá bổ sung](chang6/02_phan_bo.patch) áp sau bản vá 01. [Hướng dẫn](chang6/CHAY_LAI.md) kèm bước kiểm toán và tái lập hình. Mã nguồn trong kho giữ nguyên. Không dùng lại ba khối này để chọn cấu hình rồi báo là kiểm tra độc lập.
