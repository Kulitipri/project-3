# Chấm cuối Project III · Giảm lượt hỏi người vận hành

**Mình đề xuất dừng cải tiến thuật toán và giữ cơ chế hiện tại làm mốc chính trong báo cáo.** Cách chia lượt mới đạt 5/12 phép kiểm chính trên ba đoạn mới. Khi mỗi người trả lời sai độc lập với xác suất 5%, tổng lượt hỏi trung vị giảm từ 35,9% đến 67,1% so với cơ chế hiện tại, nhưng chỉ 1/6 trường hợp giữ đủ các tiêu chí. Trường hợp đạt là Spirit toàn hệ thống, nơi cả hai phương pháp đều phát hiện kém. Không có căn cứ khuyến nghị triển khai một trần cố định 512 lượt cho mọi luồng log.

Có hai mốc so sánh. **Cơ chế hiện tại** hỏi hai người ngay lần đầu và tự kiểm lại sau đó, không giới hạn tổng lượt. **Cách dùng chung trần** là bản thử ở vòng trước, chỉ hỏi người thứ hai từ lần gặp thứ năm. Cách phân bổ mới giữ quy tắc hỏi này nhưng dành ít nhất 308 trên 512 lượt cho lần hỏi đầu nếu cần. Mức tiết kiệm ở bảng dưới so với cơ chế hiện tại. Muốn đo riêng tác dụng của việc chia quỹ, cần so với cách dùng chung trần 512.

## Khi mỗi phiếu có xác suất sai độc lập 5%

F1 đo sự cân bằng giữa tránh báo nhầm và phát hiện đủ bất thường. Điểm càng gần 1 càng tốt. F1 đúng hạn chỉ công nhận những bất thường phát hiện ngay khi chuỗi kết thúc, đồng thời giữ mọi báo giả. Phân vị 5 (P5) cho biết mức F1 ở phía thấp của 200 lần chạy. Các cột còn lại dùng trung vị. Mỗi cặp số ghi cơ chế hiện tại trước và cách phân bổ sau.

![So sánh số lượt hỏi, F1, F1 đúng hạn và phân vị 5 trên ba đoạn mới](so_sanh.png)

| Hệ thống | Cách gom | Lượt hỏi | F1 | F1 đúng hạn | P5 | Đạt |
|---|---|---:|---:|---:|---:|---|
| Liberty | Toàn hệ thống | 311 → 193 | 0,7474 → 0,7208 | 0,3586 → 0,3399 | 0,7030 → 0,6532 | Không |
| Liberty | Theo máy | 351 → 225 | 0,7594 → 0,7245 | 0,3889 → 0,3654 | 0,7280 → 0,5798 | Không |
| Spirit | Toàn hệ thống | 653 → 358 | 0,0686 → 0,0606 | 0,0686 → 0,0606 | 0,0625 → 0,0468 | Có |
| Spirit | Theo máy | 965 → 512 | 0,0494 → 0,0348 | 0,0494 → 0,0348 | 0,0408 → 0,0282 | Không |
| Thunderbird | Toàn hệ thống | 1.426 → 512 | 0,8472 → 0,2265 | 0,6043 → 0,1422 | 0,3124 → 0,2101 | Không |
| Thunderbird | Theo máy | 1.556 → 512 | 0,7002 → 0,0936 | 0,3424 → 0,0462 | 0,1823 → 0,0888 | Không |

**Liberty có đủ lượt nhưng vẫn mất độ chính xác.** Hệ thống hỏi được cả 140 hoặc 157 mẫu. Cách phân bổ dùng trung vị 53 hoặc 68 phiếu xác nhận. Ở cả hai cách gom, F1, F1 đúng hạn và P5 giảm quá ngưỡng. Độ trễ 24 giờ cũng quan trọng ngay cả với cơ chế hiện tại. Toàn hệ thống có 75 chuỗi bất thường, trung vị 45 chuỗi chỉ được báo muộn.

**Spirit cho thấy giới hạn của tiêu chí tương đối.** Phần chấm chỉ có 9 chuỗi bất thường toàn hệ thống và 8 chuỗi theo máy. Ngay cả khi trả lời đúng, luật hiếm không hỏi đã bỏ sót 6 chuỗi ở mỗi cách gom. Các chính sách chỉ hỏi về ứng viên do luật hiếm đưa ra. Ở toàn hệ thống khi có lỗi độc lập, cách mới có trung vị 6 lần bỏ sót và 87 báo giả. Điểm F1 0,0606 đủ gần mức 0,0686 của cơ chế hiện tại để đạt tiêu chí đã khoá, nhưng chất lượng tuyệt đối rất thấp.

**Thunderbird vượt khả năng của trần ngay từ khâu hỏi lần đầu.** Có 616 và 661 mẫu hiếm khác nhau cần hỏi. Dù bỏ toàn bộ xác nhận, 512 lượt vẫn thiếu ít nhất 104 và 149 lượt để hỏi hết. Khi tính cả xác nhận, trung vị còn 261 và 297 mẫu chưa được hỏi. Cách mới luôn cảnh báo mẫu chưa hỏi nên số báo giả trung vị tăng từ 271,5 lên 5.158 toàn hệ thống và từ 257 lên 5.865 theo máy. Ngay cả đối chứng hỏi ngẫu nhiên cùng chi phí cũng đạt F1 cao hơn, lần lượt 0,5480 và 0,2567. Đối chứng này chỉ báo lần đầu với mẫu chưa hỏi và biết trước số lượt cần khớp, nên chỉ dùng để so sánh hồi cứu.

## Chia quỹ có tạo ra khác biệt trên ba đoạn mới không?

**Không có lần nào trong 2.406 cặp chạy thay đổi các chỉ số đã đo.** Mỗi cách gom trên mỗi hệ thống có một lần trả lời đúng, 200 lần sai độc lập và 200 lần sai chung theo mẫu. Khi so hai phương pháp cùng trần 512, số lượt, F1, F1 đúng hạn, số báo giả, số bỏ sót và số báo muộn đều trùng từng lần. [Bảng đối chiếu](final/comparison.csv) ghi thêm số mẫu chưa hỏi và số phiếu dùng để xác nhận.

Lý do là số phiếu xác nhận cao nhất trên ba đoạn mới chỉ bằng 164. Ngay từ đầu, giới hạn cho phép 179 phiếu và tăng dần lên 204. Vì vậy, phần giới hạn bổ sung chưa từng ngăn một yêu cầu. Ở Liberty và Spirit toàn hệ thống, ngân sách còn dư. Ở Spirit theo máy và cả hai cách gom của Thunderbird, hệ thống dùng hết 512 lượt trước khi chạm giới hạn xác nhận. Phần tiết kiệm so với cơ chế hiện tại đã xuất hiện ở phương pháp cũ dùng chung trần. Không thể ghi nhận phần này là lợi ích riêng của việc tách quỹ.

## Khi trả lời đúng và khi cả nhóm cùng sai

Bảng ghi F1 của cơ chế hiện tại trước, phương án phân bổ sau. Cột lỗi chung dùng trung vị khi có 5% xác suất đảo nhãn của mỗi mẫu và mọi người đều cùng lặp lỗi đó.

| Hệ thống | Cách gom | Lượt khi đúng | F1 khi đúng | F1 khi cùng sai | Đạt khi đúng / cùng sai |
|---|---|---:|---:|---:|---|
| Liberty | Toàn hệ thống | 296 → 188 | 0,7474 → 0,7474 | 0,7095 → 0,7095 | Có / Có |
| Liberty | Theo máy | 334 → 219 | 0,7594 → 0,7594 | 0,7100 → 0,7100 | Có / Có |
| Spirit | Toàn hệ thống | 623 → 353 | 0,0690 → 0,0690 | 0,0569 → 0,0569 | Có / Có |
| Spirit | Theo máy | 915 → 512 | 0,0533 → 0,0435 | 0,0303 → 0,0274 | Có / Có |
| Thunderbird | Toàn hệ thống | 1.356 → 512 | 0,8594 → 0,2346 | 0,5838 → 0,2246 | Không / Không |
| Thunderbird | Theo máy | 1.478 → 512 | 0,7345 → 0,0998 | 0,3181 → 0,0950 | Không / Không |

Khi trả lời đúng, phương án đạt 4/6. Khi cả nhóm cùng sai, phương án cũng đạt 4/6 theo tiêu chí tương đối. Phép thử lỗi chung được báo riêng và không cộng vào 12 phép kiểm chính. Cả cơ chế hiện tại cũng suy giảm khi nhiều người cùng lặp một sai lầm. Ví dụ ở Thunderbird theo máy, F1 của cơ chế hiện tại giảm từ 0,7345 còn 0,3181.

[Bảng tổng hợp cuối](final/summary.csv) chứa mọi mức ngân sách, kể cả các đối chứng. [Quyết định cho cách phân bổ](final/verdict_reserve.csv) và [quyết định cho cách dùng chung trần](final/verdict.csv) tách riêng từng tiêu chí. Có thể xem đường ngân sách khi sai độc lập trên [Liberty](final/liberty_iid.png), [Spirit](final/spirit_iid.png) và [Thunderbird](final/thunderbird_iid.png). Hình thoi chỉ kết quả chia quỹ ở 512. Đường xanh lá thể hiện cách cũ ở tám mức trần.

## Điều gì thay đổi trên BGL?

Trong vòng trước, mọi lượt hỏi đều tiêu từ một quỹ. Lần này, mình giữ trần 512 cho cả phần hiệu chỉnh và chấm, nhưng chỉ cho phép dùng tối đa 204 lượt để xác nhận. Như vậy có ít nhất 308 lượt dành cho câu hỏi đầu tiên nếu cần. Câu hỏi đầu vẫn được dùng phần còn dư của quỹ xác nhận. Phần dành cho xác nhận được mở từ 35% lên 40% trong 24 giờ đầu. Mình chọn tỷ lệ này vì đã biết BGL cần tối đa 295 lượt hỏi đầu ở hai cách gom. [Giao thức bổ sung](KHOA.md) ghi quyết định và cách xử lý bất đồng trước khi chạy.

Khi mỗi phiếu sai độc lập 5%, cách chia mới khắc phục được tình trạng hết lượt hỏi mẫu mới trên BGL. Đổi lại, những mẫu đã có một câu trả lời ít được kiểm tra lại hơn.

| BGL | Phương pháp | Lượt | Mẫu chưa hỏi | Mẫu thiếu phiếu thứ hai | Báo giả | F1 | F1 đúng hạn | P5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Toàn hệ thống | Hiện tại | 866 | — | — | 57 | 0,9588 | 0,9304 | 0,8808 |
| Toàn hệ thống | Chung trần | 512 | 13 | 3 | 3.086 | 0,5443 | 0,5231 | 0,5243 |
| Toàn hệ thống | Phân bổ | 499 | 0 | 29 | 93 | 0,9492 | 0,9195 | 0,5699 |
| Nửa tủ máy | Hiện tại | 735 | — | — | 44 | 0,9939 | 0,9843 | 0,9838 |
| Nửa tủ máy | Chung trần | 469 | 0 | 0 | 47 | 0,9936 | 0,9814 | 0,9692 |
| Nửa tủ máy | Phân bổ | 455 | 0 | 4 | 50 | 0,9934 | 0,9813 | 0,8951 |

Ở toàn hệ thống, cả 200 lần chạy mới đều hỏi đủ 295 mẫu và dùng hết 204 lượt xác nhận. Số lần F1 dưới 0,8 giảm từ 113 xuống 21, nhưng cơ chế hiện tại chỉ có 8 lần. Mức giảm F1 đúng hạn so với hiện tại là 0,01095, vượt mức cho phép 0,01. P5 cũng giảm 0,3108. Ở nửa tủ máy, chính sách cũ dùng chung trần đã đạt. Việc tách quỹ làm P5 giảm 0,0887 so với cơ chế hiện tại, vượt mức 0,02. Cả hai cách gom vẫn đạt khi câu trả lời luôn đúng. Tổng cộng cách phân bổ đạt 2/4 phép kiểm chính trên BGL, so với 3/4 khi dùng chung trần.

Dấu gạch ngang trong bảng cho biết chỉ số này được đo riêng cho hai phương pháp cùng trần. Cột thiếu phiếu thứ hai đếm các mẫu đã xuất hiện trong ít nhất năm chuỗi mà mới hỏi một lần. Từng cột dùng trung vị riêng, trừ P5. Chi tiết nằm trong [bảng BGL](dev/summary.csv), [kết luận theo điều kiện](dev/verdict_reserve.csv) và [đối chiếu từng lần chạy](dev/comparison.csv).

## Cách chấm và kiểm tra

Mình dùng cùng luật hiếm trong mọi phép so. Một mẫu hiếm có mặt trong tối đa năm chuỗi huấn luyện lành được dùng để đếm. Mỗi đoạn được chia theo thời điểm kết thúc chuỗi, với 40% đầu để huấn luyện, 10% để hiệu chỉnh và 50% để chấm. Mỗi câu trả lời đến sau 24 giờ. Một lượt tương ứng một người trả lời một câu. Chi phí gồm lượt gửi trong cả hai phần sau, kể cả khi giải quyết phản hồi cuối luồng. Mình không quy nhãn huấn luyện thành giờ công.

Mỗi hệ thống có hai cách gom, một cách dùng cửa sổ 100 dòng liên tiếp và một cách tách theo máy. Hai cách gom dùng chung log nên không độc lập. Người trả lời được mô phỏng từ nhãn dòng, cũng là nguồn nhãn chấm. Kết quả phản ánh hành vi của chính sách trong mô phỏng. Số lượt giảm không cho biết chính xác số giờ trực tiết kiệm được.

Mình giữ [ngưỡng đã khoá](../chang4/KHOA.md) cho từng tổ hợp. Tổng lượt trung vị phải giảm ít nhất 30% so với cơ chế hiện tại. F1 trung vị và F1 đúng hạn trung vị mỗi loại được giảm tối đa 0,01. P5 của F1 được giảm tối đa 0,02. F1 trung vị phải ít nhất ngang hỏi ngẫu nhiên cùng chi phí. Khi sai độc lập, P5 còn phải cao hơn hỏi một lần có gộp không trần. Cả 12 tổ hợp khi trả lời đúng hoặc sai độc lập đều phải đạt. Sáu phép thử lỗi chung được xét riêng. Mỗi kịch bản có nhiễu được chạy với 200 hạt giống từ 42 tới 241, không phải 200 đoạn log khác nhau. Cùng hạt giống có thể làm sai các ca khác nhau nếu hai phương pháp thay đổi thứ tự hỏi.

Mình chọn ba khối đủ 5 triệu dòng cuối cùng theo lưới từ đầu tệp, đánh số từ 0. Liberty dùng các dòng 260.000.001–265.000.000, Spirit dùng 265.000.001–270.000.000 và Thunderbird dùng 205.000.001–210.000.000, với số dòng tính từ 1 ở mỗi tệp. Không khối nào trùng các đoạn đã chấm ở bước 24–25. Không sử dụng nhãn để chọn hoặc thay thế khối. Đây là ba đoạn mới của ba hệ thống đã biết.

[Bản vá 02](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang6/02_phan_bo.patch) áp sau [bản vá 01](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang5/01_ngan_sach.patch). Mình đã áp cả hai vào bản sao sạch của commit 37af1a7 và chạy đạt [100/100 kiểm thử](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang6/kiem_thu_ban_sach.log). Tất cả 24.838 hàng kết quả cũ của BGL khớp từng giá trị. Mình kiểm lại F1 bằng số báo giả, bỏ sót và báo muộn, đối chiếu chi phí ngẫu nhiên riêng từng giai đoạn và tính lại từng quyết định đạt từ bảng gốc. Xem [kiểm tra BGL](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang6/dev.log), [kiểm tra ba đoạn](https://github.com/Kulitipri/project-3/blob/9ed2e8c/nghien_cuu/chang6/final.log) và [hướng dẫn tái lập](CHAY_LAI.md).

## Kết luận để đưa vào báo cáo Project III

Việc dành lượt cho mẫu mới giúp giảm số báo giả trung vị trên BGL toàn hệ thống từ 3.086 xuống 93 khi mỗi phiếu có xác suất sai độc lập 5%. Tuy nhiên, thay đổi này làm giảm độ ổn định ở cách gom theo nửa tủ máy và không thay đổi các chỉ số trên ba đoạn mới so với cách dùng chung trần. Cùng 5 triệu dòng log, số mẫu cần hỏi lần đầu dao động từ 140 đến 661. Một ngân sách cố định 512 lượt không bảo đảm vừa giảm chi phí vừa giữ hiệu quả phát hiện.

Kết quả 0,957 của tám đoạn trước vẫn mô tả phép đo cũ. Ba đoạn lần này được chọn theo vị trí, không lọc theo số lỗi, nên cần trình bày riêng. Đặc biệt, Spirit cho thấy khi luồng có ít lỗi và nhiều bất thường không kích hoạt luật hiếm, việc hỏi chỉ trên các ứng viên đó có giới hạn rõ ràng.

Mình đề xuất kết thúc phần thuật toán ở đây. Nếu mở rộng nghiên cứu sau này, có thể theo dõi tốc độ xuất hiện mẫu mới theo ngày để dự báo nhu cầu và báo sớm nguy cơ cạn lượt. Cách này cần thêm bộ đếm theo thời gian và có thể dự báo thấp khi log đột ngột thay đổi. Muốn kiểm chứng cần đo số mẫu chưa hỏi, báo giả lặp, F1 đúng hạn và P5 trên các đoạn khác. Đây là đề xuất chưa thử nghiệm.
