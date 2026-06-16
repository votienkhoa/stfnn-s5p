# Tóm tắt

**Tên đề tài**: Suy luận PM2.5 theo không gian dùng Spatio-Temporal Field Neural Network kết hợp dữ liệu Sentinel-5P

**Sinh viên thực hiện**: VÕ TIẾN KHOA

**Số thẻ SV**: 102190003          **Lớp**: .........................

**Giảng viên hướng dẫn**: TS. Phạm Minh Tuấn

Ô nhiễm không khí, đặc biệt là bụi mịn PM2.5, là yếu tố nguy cơ hàng đầu đối với sức khỏe cộng đồng tại các đô thị lớn. Tuy nhiên, mạng lưới quan trắc mặt đất hiện nay có mật độ không đồng đều và dữ liệu thường thiếu hụt, hạn chế khả năng giám sát chất lượng không khí trên diện rộng. Trong khi đó, các phương pháp suy luận PM2.5 hiện hành chủ yếu dựa trên nội suy heuristic, không khai thác được cấu trúc không-thời gian phức tạp của trường ô nhiễm cũng như các nguồn dữ liệu vệ tinh quan trắc khí quyển.

Trước thách thức này, đề tài "Suy luận PM2.5 theo không gian dùng Spatio-Temporal Field Neural Network kết hợp dữ liệu Sentinel-5P" được triển khai nhằm đề xuất một hướng tiếp cận học sâu cho bài toán khôi phục PM2.5 tại các trạm bị che. Cụ thể, mô hình đề xuất dựa trên kiến trúc **Spatio-Temporal Field Neural Network (STFNN)**, biểu diễn chất lượng không khí như một trường liên tục trong không gian-thời gian thay vì đồ thị rời rạc, kết hợp biến thể **Residual STFNN** với Spatial IDW làm điểm tựa và cơ chế **Quantize-Embed** cho dữ liệu **Sentinel-5P TROPOMI**. Phương pháp này cho phép mô hình bắt đầu từ một baseline không gian hợp lý và chỉ học phần hiệu chỉnh còn lại, qua đó giảm rủi ro suy biến về nội suy đơn giản và buộc nhánh đặc trưng đóng góp vào phần sai lệch của heuristic khoảng cách.

Bên cạnh đó, đồ án còn xây dựng khung chẩn đoán đa góc gồm probe model, component ablation và attention visualization, cho phép phân tích cơ chế hoạt động bên trong checkpoint đã huấn luyện, đặc biệt là kiểm tra hiện tượng **mode collapse** của nhánh đặc trưng và xác định vai trò thực sự của từng thành phần.

Hiệu quả của mô hình được đánh giá trên hai dataset PM2.5 hourly tương phản, một làm benchmark chính và một làm đối chiếu để kiểm tra tính tổng quát của kết luận. Kết quả thực nghiệm cho thấy Residual STFNN không chỉ cải thiện đáng kể độ chính xác khôi phục PM2.5 so với các baseline truyền thống và phương pháp học sâu khác, mà còn cung cấp bằng chứng đa dataset rằng cách tích hợp Sentinel-5P dưới dạng đặc trưng điểm theo ngày chưa tạo đóng góp đáng kể — gợi mở các hướng tích hợp giàu cấu trúc hơn cho công trình mở rộng.
