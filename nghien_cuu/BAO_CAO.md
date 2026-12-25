# Giảm số lần hỏi người vận hành khi phát hiện bất thường trong log

## Kết luận sau khi chấm ba đoạn mới

**Phương án phân bổ 512 lượt hỏi đạt 5/12 phép kiểm chính.** Trong sáu trường hợp có lỗi độc lập 5%, phương án giảm 35,9–67,1% số lượt so với cơ chế hiện tại nhưng chỉ đạt đủ yêu cầu ở một trường hợp. Riêng Thunderbird cần tới 616 hoặc 661 lượt nếu muốn hỏi mỗi mẫu hiếm một lần. Tôi đề xuất giữ cơ chế hiện tại làm mốc so sánh và kết thúc vòng cải tiến. [Báo cáo chấm cuối](chang6/KET_QUA.md) có số liệu, [hình tổng hợp](chang6/so_sanh.png) và [lệnh tái lập](chang6/CHAY_LAI.md).

Phần bên dưới ghi lại vòng nghiên cứu ban đầu trên BGL trước khi chạy ba đoạn mới. Ở vòng ban đầu, “cách mới” chỉ cách dùng chung trần. Vòng cuối bổ sung cách dành lượt cho mẫu mới và so cả hai trên cùng dữ liệu.

## Tóm tắt một trang của vòng ban đầu

**Quyết định đề xuất là giữ cơ chế hiện tại cho đến khi giải quyết được việc hết lượt hỏi giữa luồng.** Trên dữ liệu phát triển Blue Gene/L (BGL), phương pháp thử nghiệm giảm được hơn 36% tổng số lượt ở cả hai cách gom. Tuy nhiên, khi từng câu trả lời có xác suất sai độc lập 5%, phương pháp mới thất bại ở phép thử chính toàn hệ thống. Với trần 512 lượt, F1 trung vị chỉ còn 0,5443, thấp hơn cả hỏi ngẫu nhiên cùng số lượt (0,7112).

F1 là trung bình điều hoà giữa tỉ lệ cảnh báo đúng và tỉ lệ phát hiện bất thường. Tôi chấm thêm **F1 đúng hạn** bằng cách coi chuỗi bất thường chỉ được báo sau khi chuỗi kết thúc là bỏ sót, đồng thời giữ mọi báo giả. Mỗi lượt là một người trả lời một câu về một mẫu log, tức khuôn chung của các dòng sau khi che giá trị thay đổi. Cơ chế hiện tại hỏi hai người ngay, sau đó hỏi lại khi số lần gặp tăng gấp mười. Cách mới hỏi một người và chỉ xin phiếu thứ hai khi gặp mẫu trong năm chuỗi. Hệ thống nhận mỗi câu trả lời sau 24 giờ kể từ lúc gửi câu hỏi.

| Cách gom và mức sai | Lượt hiện tại → mới | F1 hiện tại → mới | F1 đúng hạn hiện tại → mới | Số chuỗi xấu báo muộn hiện tại → mới |
|---|---:|---:|---:|---:|
| Toàn hệ thống, đúng | 807 → 506 | 0,9602 → 0,9602 | 0,9330 → 0,9327 | 101 → 102 |
| Theo nửa tủ máy (midplane), đúng | 686 → 434 | 0,9940 → 0,9940 | 0,9844 → 0,9818 | 165 → 208 |
| Toàn hệ thống, sai độc lập 5% | 866 → 512 | 0,9588 → 0,5443 | 0,9304 → 0,5231 | 101 → 101 |
| Midplane, sai độc lập 5% | 735 → 469 | 0,9939 → 0,9936 | 0,9843 → 0,9814 | 165 → 207 |

Các số là trung vị từng cột của 200 lần khi có nhiễu và một lần với đáp án đúng. Ngân sách bao gồm cả phần hiệu chỉnh và phần chấm. Khi sai độc lập, toàn hệ thống dùng hết 512 lượt trong 200/200 lần. Trong tổng các lần báo giả, **84,0% có ít nhất một mẫu chưa được hỏi**. Khi hết lượt, chính sách luôn báo những mẫu này. Midplane không chạm trần lần nào. Sự khác biệt này làm cho một mức trần chung thiếu ổn định.

**Tín hiệu đáng thử tiếp.** Trần 768 đã nằm trong dãy khảo sát trước khi chạy. Khi sai độc lập, toàn hệ thống thực dùng trung vị 543 lượt, ít hơn 37,3% so với 866 lượt, F1 đạt 0,9551 và F1 đúng hạn đạt 0,9269. Midplane vẫn dùng 469 lượt và giữ F1 0,9936. Cả hai luồng đều không chạm 768. Đây là kết quả thăm dò sau khi xem đường ngân sách. Mốc kiểm chính vẫn là 512.

**Hai giới hạn của kết luận.** Khi cả nhóm cùng sai về một mẫu, các phiếu xác nhận cùng lặp lỗi. Trên toàn hệ thống, cả hai chính sách có F1 trung vị 0,8677 và phân vị 5 chỉ 0,4156. Phân vị 5 là mốc ở đuôi thấp của các lần mô phỏng. Ngoài ra, khi tính lại số cũ ở bước 25, F1 trung bình có hỏi từ 0,9573 xuống 0,9260 nếu đòi hỏi báo ngay. Chỉ còn 12/16 ô vượt không hỏi. Các ô này đo tám đoạn của ba hệ thống. Tôi không dùng chúng để chọn cấu hình.

**Bước tiếp theo có thể kiểm chứng** là dành trước một phần số lượt cho mẫu mới, giới hạn riêng phần xác nhận và theo dõi số mẫu chưa được hỏi cùng số báo giả lặp khi hết lượt. Tôi chưa chạy thay đổi này. [Lệnh chấm cuối](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/CHAY_LAI.md) giữ nguyên cấu hình đã khoá, sử dụng ba đoạn mới chọn theo vị trí, chưa chạy trên ba đoạn đó.

---

## 1. Bằng chứng nào đã được kiểm tra?

Tôi dùng commit `37af1a7` và môi trường ảo Python 3.12.14 của dự án. Tôi kiểm mã MD5 của BGL.zip, chạy lại bước tách mẫu trong bản sao và so từng phần tử của năm mảng dữ liệu với bản có sẵn. Các mảng đều khớp. Mốc F1 toàn hệ thống không hỏi là 0,2104704258, làm tròn bốn chữ số là 0,2105. Cách viết 0,2104 trong bàn giao khớp khi cắt chữ số. Ở midplane, F1 không hỏi là 0,449836. Hai mốc có hỏi lần lượt là 0,960181 và 0,993984. [Log tái lập](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/moc.log) và [chi tiết môi trường](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/TIEN_DO.md) ghi phép đối chiếu.

Tôi giữ 40% chuỗi đầu để huấn luyện (train), 10% tiếp theo để hiệu chỉnh và khởi động (tune), 50% cuối để chấm (eval). Chuỗi toàn hệ thống gồm tối đa 100 dòng liên tiếp. Midplane gom theo nửa tủ máy và cắt khi đủ 100 dòng hoặc có khoảng nghỉ trên một giờ. Thời điểm cuối chuỗi quyết định thứ tự xử lý. Mẫu hiếm có mặt trong tối đa năm chuỗi thuộc tập huấn luyện đã lọc lành và lấy tối đa 20.000 chuỗi. Cột nhãn của dòng liên quan cung cấp đáp án giả lập. Cũng chính cột đó xác định chuỗi nào chứa bất thường. Việc mô phỏng có chờ 24 giờ nhưng người trả lời được cấp thông tin rất mạnh.

| Nội dung | Bằng chứng và giới hạn |
|---|---|
| Nguồn nhãn | [Phần nhãn và phản hồi](chang1/A_nhan_va_tuong_lai.md) cho thấy 99,932% dòng BGL trùng nhãn đa số của mẫu tính trên toàn log. Chỉ dùng nhãn lần đầu cho 99,779%. Nếu người trả lời chỉ biết nhãn chuỗi, cơ chế hiện tại còn 0,617 toàn hệ thống. Tỉ lệ đa số là phép mô tả hồi cứu. |
| Chi phí | Để lọc chuỗi lành cần nhãn của 18.992 chuỗi toàn hệ thống hoặc 39.412 chuỗi midplane. Đây là nhu cầu thông tin, chưa quy được thành giờ công. Với đáp án đúng, 807 lượt là 78 lượt trước phần chấm và 729 trong phần chấm. 686 lượt gồm 231 và 455. BGL có thời lượng eval 171,19 và 123,04 ngày. Mức 82 lượt mỗi ngày thuộc các đoạn cũ của ba hệ thống khác. |
| Đối chứng | [Phần đối chứng](chang1/B_doi_chung.md) so cùng số lượt riêng hai giai đoạn, 50 lịch ngẫu nhiên mỗi biến thể. Hỏi một lần có gộp bằng F1 của cơ chế hiện tại khi luôn đúng. Không có lần tách khoá ở hai phép chia này. Chỉ im sau lần đầu làm F1 còn 0,0631 và 0,0084. |
| Phản hồi mất hoặc sai | [Bảng 72 cấu hình](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang1/c1a_tra_loi.csv) gồm 2.724 mô phỏng. Khi cố tình làm mất 10% phiếu mà không báo hết hạn, F1 toàn hệ thống còn 0,847. Gửi lại đến khi có đáp án đưa F1 về 0,960 nhưng tăng lên 809 lượt trong eval. Đây là mô phỏng mất phiếu, mã gốc mặc định luôn nhận đủ. |
| Sự cố | [Kiểm toán thống kê](chang1/C_thong_ke.md) gom các dòng lỗi cùng mẫu cách nhau tối đa một giờ. Chấp nhận bất kỳ lý do nào trong chuỗi cho số đợt bỏ sót từ 3 lên 74 trên 816 đợt toàn hệ thống. [Phản biện độc lập](chang1/D_phan_bien.md) đòi hỏi chính mẫu lỗi có thể gây báo cho kết quả 134 lên 135, và 94 giữ nguyên trên 575 đợt midplane. BGL thiếu mã sự cố thực, nên các đợt này chỉ là đại diện. |
| Độ độc lập | Tám đoạn của ba hệ thống cho mức tăng trung bình theo đoạn 0,284649. Khi cân đều theo hệ thống, mức tăng còn 0,2560. Khoảng 95% lấy mẫu lại theo hệ thống từ 0,027 đến 0,536 trùng các cực trị của ba hệ. Kiểm định dấu hai phía cho p bằng 0,25. [Đối chiếu 16 ô](chang1/E_kiem_tra_cheo.md) sử dụng bảng kết quả cũ, không huấn luyện lại. |

Tôi kế thừa kết quả ở các mốc cuốn chiếu và một số kiểm tra nhãn, độ trễ từ phiên trước. Các phép chạy mới gồm tái lập BGL, toàn bộ mục phản hồi, đối chứng chọn ngẫu nhiên cùng phép lấy mẫu lại, các module thống kê, phản biện độc lập, tính lại điểm đúng hạn từ số đếm cũ và thí nghiệm chính sách mới. Tôi không huấn luyện lại mạng DeepLog, không chạy thêm HDFS hay Photon. [Nhật ký vòng kiểm](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/VONG_KIEM.md) phân biệt các kết luận đã đổi sau phản biện.

## 2. Công trình liên quan và phạm vi đóng góp

[Bảng công trình, mức đọc và đoạn Related work](chang2/BANG_CONG_TRINH.md) liên kết tới các ghi chú theo chủ đề. [Bảng tính mới](chang3/TINH_MOI.md) đối chiếu từng thành phần. [ScaleAD](https://arxiv.org/pdf/2306.05032) đã hỏi theo độ hiếm và lưu kết luận trong cụm. [Photon](https://arxiv.org/pdf/2612.04258) đã so với hỏi mọi mẫu mới, đo lỗi do lưu phán quyết sai và đề xuất nhiều xác nhận cho mẫu lớn. Tác giả công bố [mã](https://github.com/superloglabs/photon) và [trọng số](https://huggingface.co/superloglabs/photon-1.0). [Mã chấm của Photon](https://github.com/superloglabs/photon/blob/main/reproduction/photon_repro/evaluator.py#L118-L168) cập nhật ngay sau dự đoán, lấy phán quyết theo đa số của mẫu trên toàn tập. Không có độ trễ phản hồi 24 giờ trong phép chấm này.

Vì các giao thức khác nhau, 152 lượt của Photon trên bốn hệ thống không thể so trực tiếp với lượt theo ngày hay lượt trên nửa cuối BGL ở đây. Đóng góp khả dĩ của nghiên cứu là phép so các chính sách dưới cùng thời gian chờ, ngân sách và giả định lỗi. Bằng chứng hiện tại không hỗ trợ tuyên bố thuật toán đầu tiên, giảm thời gian lao động thật hay vượt Photon.

## 3. Thiết kế đã khoá và cách đọc kết quả

Tôi giữ ba trong [chín phương án](chang4/THIET_KE.md), triển khai cách xác nhận theo số chuỗi. [Giao thức](chang4/KHOA.md) và [mã kiểm tra nội dung](chang4/khoa.sha256) được ghi trước khi viết và chạy cách mới. Khi hai người khác ý, hệ thống xin phiếu thứ ba. Nếu từng có bất đồng và mẫu đã xuất hiện trong ít nhất 50 chuỗi, hệ thống xin thêm hai phiếu nếu còn đủ lượt. Tất cả đều hỏi về ca đầu. Khi chờ mà chưa có kết luận, chuỗi được giữ nếu không có lý do khác buộc báo. Khi hết trần, mọi mẫu chưa hỏi đều gây báo. Chính sách mới không kiểm định kỳ trên ca khác và không tách khoá. Vì vậy nó có thể phản ứng kém hơn khi mẫu đổi nghĩa.

Trần áp cho tổng lượt thực gửi, gồm cả lúc xử lý các phản hồi sau dòng cuối. Tôi vẽ tám mốc từ 0 tới 1.024. Đối chứng hỏi một lần có gộp dùng cùng trần và có thêm mốc không giới hạn. Đối chứng ngẫu nhiên chọn đều cặp chuỗi và mẫu hiếm, khớp số lượt đã dùng của cách mới ở từng phần và từng lần mô phỏng. Không cần lấy bù có hoàn lại ở bất kỳ ô nào. Khi chưa được hỏi, đối chứng này chỉ báo lần đầu, khác với chế độ luôn báo của cách mới. Đặc biệt ở trần 0, hai điểm này đại diện hai chính sách không hỏi khác nhau. Đối chứng biết trước tổng số cơ hội và tổng lượt cần khớp, nên chỉ dùng để so hồi cứu.

Để đạt, cách mới phải giảm ít nhất 30% tổng lượt, mất tối đa 0,01 ở cả hai trung vị F1, mất tối đa 0,02 ở phân vị 5, ít nhất ngang trung vị ngẫu nhiên và hơn phân vị 5 của hỏi một lần khi sai độc lập. Mỗi điều kiện phải đúng ở cả hai cách gom. [Bảng quyết định](chang5/bgl/verdict.csv) ghi riêng từng điều kiện. [Bảng tổng hợp](chang5/bgl/summary.csv) gồm 162 hàng, tính từ 24.838 hàng kết quả. Tôi không cộng điểm các cách gom để bù cho ô trượt.

## 4. Kết quả trên dữ liệu phát triển BGL

### 4.1. Khi người trả lời luôn đúng

Tại trần 512, cách mới đạt cả hai phép kiểm và tiết kiệm 37,3% lượt toàn hệ thống, 36,7% lượt midplane. Tuy vậy, nếu có thể bảo đảm mọi câu trả lời đều đúng, chỉ hỏi một lần có gộp đã đạt cùng F1 với 295 và 251 lượt. Phần chi phí xác nhận chỉ có thể được biện minh bằng khả năng chịu lỗi.

| Cách hỏi | Lượt toàn hệ thống | F1 | F1 đúng hạn | Lượt midplane | F1 | F1 đúng hạn |
|---|---:|---:|---:|---:|---:|---:|
| Hiện tại | 807 | 0,9602 | 0,9330 | 686 | 0,9940 | 0,9844 |
| Hỏi một lần có gộp | 295 | 0,9602 | 0,9330 | 251 | 0,9940 | 0,9844 |
| Xác nhận theo số chuỗi | 506 | 0,9602 | 0,9327 | 434 | 0,9940 | 0,9818 |
| Ngẫu nhiên cùng số lượt | 506 | 0,8235 | 0,7872 | 434 | 0,9700 | 0,9627 |
| Dùng thêm nhãn lịch sử (H1) | 192 | 0,9614 | 0,9342 | 141 | 0,9944 | 0,9850 |

H1 dùng nhãn từng dòng của 40% đầu để tránh hỏi lại mẫu đã biết. Đầu vào này chi tiết hơn nhãn lành hay bất thường của cả chuỗi mà luật hiếm cần để huấn luyện. Các số của H1 chỉ có ý nghĩa thăm dò khi tổ chức đã có sẵn loại nhãn đó. Ở midplane, cách mới giữ nguyên F1 nhưng làm tăng từ 165 lên 208 chuỗi bất thường báo muộn. Cần tính riêng sự đánh đổi này nếu người trực phải phản ứng ngay.

![BGL khi mọi phản hồi đều đúng. Mỗi hàng biểu diễn một cách gom, với bốn thước đo theo trần lượt hỏi.](chang5/bgl/BGL_clean.png)

### 4.2. Khi mỗi phiếu có xác suất sai độc lập 5%

Tôi dùng 200 hạt giống từ 42 đến 241, tức 200 trạng thái khởi tạo bộ sinh số ngẫu nhiên. Số thứ tự phiếu thay đổi theo phương pháp nên cùng hạt có thể đảo nhãn ở các ca khác nhau. Bảng ghi trung vị, trừ cột phân vị 5 (P5) và cột đếm số lần F1 dưới 0,8. Đối chứng hỏi một lần không chạm 512 nên có cùng kết quả khi bỏ trần.

| Cách gom | Cách hỏi | Tổng lượt | F1 | P5 | F1 đúng hạn | Báo muộn | F1 dưới 0,8 trên 200 lần |
|---|---|---:|---:|---:|---:|---:|---:|
| Toàn hệ thống | Hiện tại | 866 | 0,9588 | 0,8808 | 0,9304 | 101 | 8 |
| Toàn hệ thống | Hỏi một lần | 295 | 0,8475 | 0,4035 | 0,8205 | 100 | 74 |
| Toàn hệ thống | Ngẫu nhiên | 512 | 0,7112 | 0,4080 | 0,6791 | 88 | 175 |
| Toàn hệ thống | **Xác nhận, trần 512** | **512** | **0,5443** | **0,5243** | **0,5231** | **101** | **113** |
| Toàn hệ thống | H1 | 192 | 0,8831 | 0,4887 | 0,8583 | 100 | 46 |
| Midplane | Hiện tại | 735 | 0,9939 | 0,9838 | 0,9843 | 165 | 0 |
| Midplane | Hỏi một lần | 251 | 0,9517 | 0,6782 | 0,9425 | 164 | 37 |
| Midplane | Ngẫu nhiên | 469 | 0,8903 | 0,7687 | 0,8763 | 145,5 | 29 |
| Midplane | **Xác nhận, trần 512** | **469** | **0,9936** | **0,9692** | **0,9814** | **207** | **4** |
| Midplane | H1 | 141 | 0,9625 | 0,7158 | 0,9536 | 161 | 36 |

**Ba trong bốn phép kiểm chính đạt. Giả thuyết chung bị bác bỏ theo tiêu chí đã khoá.** Toàn hệ thống giảm 40,9% lượt và có P5 cao hơn hỏi một lần, nhưng trượt bốn điều kiện về F1, F1 đúng hạn, P5 so với hiện tại và F1 so với ngẫu nhiên. F1 trung bình của cách mới ở đây là 0,6913, cao hơn trung vị 0,5443. Lần kém nhất chỉ đạt 0,4614. Ở midplane, 36,2% lượt được tiết kiệm, nhưng vẫn có bốn lần F1 dưới 0,8 và lần kém nhất là 0,7174.

Mốc P5 khoảng 0,954 của cơ chế hiện tại trong bảng phản hồi cũ dựa trên 40 lần. Với 200 lần ở đây, P5 chỉ đạt 0,8808. Do P5 của 40 lần phụ thuộc mạnh vào vài lần kém nhất, không nên dùng mốc cũ để bảo đảm mức phục vụ. Mọi lần mô phỏng dùng cùng một luồng BGL, nên việc tăng số lần chỉ giúp đo biến thiên do phản hồi.

![BGL khi mỗi phiếu sai độc lập với xác suất 5%. Ở trần 512, F1 toàn hệ thống vẫn thấp trong khi midplane đã ổn định.](chang5/bgl/BGL_iid.png)

### 4.3. Khi cả nhóm cùng hiểu sai một mẫu

Ở mỗi lần chạy, tôi đảo đáp án theo mã mẫu với xác suất 5% rồi giữ cố định cho mọi người. Cơ chế hiện tại, cách mới và hỏi một lần có cùng F1 trung vị và P5 trên từng cách gom. Việc xác nhận cùng một ca nhiều lần không bổ sung thông tin khi tất cả lặp cùng lỗi.

| Cách gom | F1 trung vị | P5 | Số lần F1 dưới 0,8 | F1 đúng hạn hiện tại → mới | Báo muộn hiện tại → mới | F1 ngẫu nhiên |
|---|---:|---:|---:|---:|---:|---:|
| Toàn hệ thống | 0,8677 | 0,4156 | 65/200 | 0,8387 → 0,8387 | 100 → 100 | 0,7418 |
| Midplane | 0,9545 | 0,7147 | 40/200 | 0,9446 → 0,9420 | 164 → 207 | 0,9368 |

Cách mới đạt tiêu chí tương đối so với cơ chế hiện tại trong phép thử này. Tuy nhiên, chỉ riêng trên toàn hệ thống đã có gần một phần ba số lần F1 dưới 0,8. Kết quả không bảo đảm khả năng chống lỗi chung. Muốn sửa loại lỗi này cần kiểm tra bằng nguồn thông tin độc lập, chẳng hạn hồ sơ xử lý sự cố. Tôi chưa thử nghiệm nguồn đó.

![BGL khi cả nhóm sai chung theo mẫu. Các đường F1 trùng nhau ở ngân sách đủ lớn.](chang5/bgl/BGL_common.png)

## 5. Điều gì xảy ra khi gần hết lượt?

Tôi [kiểm lại 800 tổ hợp](chang5/CHAN_DOAN.md) sau khi xem kết quả. Trên toàn hệ thống khi sai độc lập, mọi lần đều dùng hết 512 lượt. Trung vị còn 13 mẫu chưa từng được hỏi. Trong 384.335 báo giả cộng trên 200 lần mô phỏng, 322.800 báo giả chứa ít nhất một mẫu như vậy. Một chuỗi có thể có nhiều lý do gây báo, nên 84,0% là tỉ lệ cùng xuất hiện. Không thể quy toàn bộ số đó cho riêng việc hết lượt.

Khi nâng trần thăm dò lên 768, không lần nào dùng hết lượt. Số báo giả trung vị toàn hệ thống giảm từ 3.086 xuống 71. Tổng lượt thực dùng trung vị là 543, gồm 57 trước phần chấm và 486 trong phần chấm. F1 trung vị đạt 0,9551, P5 đạt 0,8637, F1 đúng hạn đạt 0,9269 và trung vị có 101 chuỗi xấu báo muộn. Vẫn còn 4/200 lần F1 dưới 0,8, thấp nhất 0,5660. Ở midplane, không lần nào hết 512 lượt nên tăng trần không thay đổi kết quả. Hai cách gom trên cùng BGL cho thấy cần xem số lượt còn lại cùng với số mẫu mới xuất hiện trong thời gian còn lại.

**Đề xuất chưa thử nghiệm.** Tôi đề xuất dành riêng lượt cho lần hỏi đầu, chỉ cho phép xác nhận tiêu phần còn lại và giải phóng dần phần dự phòng theo thời gian. Cách này cần hai bộ đếm và một hàng đợi. Nếu phân bổ quá ít cho xác nhận, một kết luận sai có thể tồn tại lâu hơn. Trước khi chạy cần khoá tỷ lệ chia trên dữ liệu phát triển, giữ cùng tổng trần rồi đo số mẫu chưa hỏi, báo giả lặp, số ca chờ xác nhận, P5 và F1 đúng hạn. Chưa có căn cứ chọn tỷ lệ hoặc áp dụng cơ chế này cho người trực.

## 6. Bản vá và phép chấm cuối

Tôi đã áp [bản vá chính](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/01_ngan_sach.patch) vào bản sao sạch của commit đã nêu. [Cả 94 kiểm thử đều đạt](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/kiem_thu.log), gồm 12 kiểm thử bổ sung. Phần chấm cuối chỉ được kiểm bằng dữ liệu nhân tạo. [Hướng dẫn chạy](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/CHAY_LAI.md) tạo bản sao tạm, kiểm tra bản vá, chạy kiểm thử và lưu kết quả ở thư mục riêng.

Tôi chọn khối 5 triệu dòng đầy đủ cuối cùng trên lưới tính từ đầu tệp, đánh số từ 0. [Số dòng đã đếm](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/so_dong.log) cho khối 52 của Liberty, 53 của Spirit và 41 của Thunderbird. Cả ba không giao các đoạn đã chấm ở bước 24 và 25. Tôi chưa chấm chúng và không dùng nhãn eval để chọn khối. Nếu không có bất thường trong phần chấm, vẫn phải giữ khối, báo chi phí và báo giả, để F1 chưa xác định. Ba hệ thống đều đã có mặt ở nghiên cứu trước nên phép chấm này chỉ đo khả năng chuyển sang đoạn thời gian mới. Trần chính vẫn là 512.
