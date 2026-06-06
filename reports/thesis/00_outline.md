# Sườn Báo Cáo Đồ Án

> Source of truth cho cấu trúc báo cáo. DOCX chỉ nên được tạo ở giai đoạn format cuối.

## MỞ ĐẦU

1. Đặt vấn đề
2. Mục tiêu đề tài
3. Phạm vi đề tài
4. Đóng góp chính
5. Cấu trúc báo cáo

## CHƯƠNG 1. CƠ SỞ LÝ THUYẾT

### 1.1. Bài toán suy luận/nội suy chất lượng không khí

#### 1.1.1. PM2.5 và ý nghĩa môi trường

#### 1.1.2. Hệ thống quan trắc mặt đất và vấn đề dữ liệu thưa

#### 1.1.3. Bài toán spatial PM2.5 inference

### 1.2. Các phương pháp nền

#### 1.2.1. Spatial IDW

#### 1.2.2. Spatio-temporal IDW

#### 1.2.3. KNN và Random Forest cho bài toán nội suy

#### 1.2.4. Hạn chế của các phương pháp truyền thống

### 1.3. Học sâu cho dữ liệu không-thời gian

#### 1.3.1. Dữ liệu trạm dưới dạng đồ thị

#### 1.3.2. Graph Neural Networks và attention

#### 1.3.3. Masked modeling và GraphMAE-style baseline

### 1.4. Spatio-Temporal Field Neural Network

#### 1.4.1. Mục tiêu và biểu diễn trường không-thời gian

#### 1.4.2. Masked reconstruction và neighbor aggregation

##### 1.4.2.1. Query node và neighbor node

##### 1.4.2.2. Mask reconstruction

##### 1.4.2.3. Spatial aggregation

#### 1.4.3. Kiến trúc STFNN

##### 1.4.3.1. FeatFusion

##### 1.4.3.2. RingEstimation

##### 1.4.3.3. STAttention

##### 1.4.3.4. PyramidalInference

##### 1.4.3.5. STNeVF wrapper

#### 1.4.4. Hàm mục tiêu, curl regularization và mode collapse

##### 1.4.4.1. Reconstruction loss

##### 1.4.4.2. Curl regularization

##### 1.4.4.3. Ý nghĩa thực nghiệm của curl

##### 1.4.4.4. Rủi ro mode collapse

### 1.5. Sentinel-5P TROPOMI

#### 1.5.1. Tổng quan Sentinel-5P

#### 1.5.2. Các sản phẩm sử dụng: CO, NO2, SO2, aerosol index

#### 1.5.3. Cách sử dụng dữ liệu daily làm atmospheric background

#### 1.5.4. Hạn chế: missing, mây, column-vs-surface, độ lệch thời gian

### 1.6. Chỉ số đánh giá

#### 1.6.1. MAE

#### 1.6.2. RMSE

#### 1.6.3. MAPE và hạn chế với PM2.5 thấp

#### 1.6.4. Phân tích sai số theo cặp và bootstrap nếu dùng

### 1.7. Kết luận chương

## CHƯƠNG 2. PHƯƠNG PHÁP ĐỀ XUẤT

### 2.1. Tổng quan hệ thống

#### 2.1.1. Mục tiêu bài toán

#### 2.1.2. Sơ đồ pipeline tổng thể

#### 2.1.3. Thiết lập input/output

### 2.2. Thu thập và xây dựng dữ liệu

#### 2.2.1. Dữ liệu PM2.5 từ OpenAQ

#### 2.2.2. Dữ liệu khí tượng từ Open-Meteo

#### 2.2.3. Dữ liệu Sentinel-5P từ Google Earth Engine

#### 2.2.4. Xây dựng tensor dữ liệu dạng `(T, N, C)`

#### 2.2.5. Xử lý missing, chuẩn hóa và kiểm tra leakage

### 2.3. Tái lập và điều chỉnh STFNN

#### 2.3.1. Input format của source STFNN gốc

#### 2.3.2. Điều chỉnh schema cho dữ liệu Korea/Thailand

#### 2.3.3. Monthly round-robin split

#### 2.3.4. Cấu hình huấn luyện

### 2.4. Tích hợp Sentinel-5P

#### 2.4.1. S5P dưới dạng point feature theo trạm

#### 2.4.2. Daily feature broadcast cho dữ liệu hourly

#### 2.4.3. Quantize-Embed S5P

#### 2.4.4. Các hạn chế kỳ vọng của cách tích hợp này

### 2.5. Biến thể Residual STFNN

#### 2.5.1. Động cơ

#### 2.5.2. Spatial IDW anchor

#### 2.5.3. Công thức residual target

#### 2.5.4. Kỳ vọng: ép mô hình học correction thay vì học lại toàn bộ nội suy

### 2.6. Hệ baseline so sánh

#### 2.6.1. Global mean, station mean

#### 2.6.2. Spatial IDW và ST-IDW

#### 2.6.3. Persistence như autoregressive reference

#### 2.6.4. KNN, Random Forest

#### 2.6.5. GraphMAE-style masked autoencoder

### 2.7. Khung chẩn đoán mô hình

#### 2.7.1. Feature masking

#### 2.7.2. Component ablation

#### 2.7.3. Attention visualization

#### 2.7.4. Phân tích đóng góp của S5P

### 2.8. Giao thức đánh giá

#### 2.8.1. Train/validation/test split

#### 2.8.2. Mask ratio, k_top, window, skip_step

#### 2.8.3. Các metric chính

#### 2.8.4. Nguyên tắc so sánh công bằng

### 2.9. Kết luận chương

## CHƯƠNG 3. TRIỂN KHAI VÀ ĐÁNH GIÁ

### 3.1. Môi trường triển khai

#### 3.1.1. Cấu trúc project

#### 3.1.2. Phần cứng và thư viện

#### 3.1.3. Notebook, checkpoint và experiment registry

### 3.2. Thống kê dữ liệu

#### 3.2.1. Korea dataset

#### 3.2.2. Thailand dataset

#### 3.2.3. Missing rate, coverage và phân phối PM2.5

#### 3.2.4. Trực quan hóa vị trí trạm

#### 3.2.5. Thống kê S5P missing

### 3.3. Kết quả chính trên Korea

#### 3.3.1. Bảng so sánh baseline

#### 3.3.2. STFNN baseline

#### 3.3.3. Residual STFNN

#### 3.3.4. So sánh với KNN, RF, GraphMAE-style

#### 3.3.5. Nhận xét về Persistence baseline

### 3.4. Phân tích đóng góp của Sentinel-5P

#### 3.4.1. With S5P vs without S5P

#### 3.4.2. Feature masking

#### 3.4.3. Kết quả S5P không cải thiện đáng kể

#### 3.4.4. Giải thích nguyên nhân có thể

### 3.5. Chẩn đoán STFNN

#### 3.5.1. Mode collapse của feature path

#### 3.5.2. Vai trò của attention path

#### 3.5.3. Component ablation

#### 3.5.4. Attention visualization

### 3.6. So sánh chéo với Thailand

#### 3.6.1. Tóm tắt setup Thailand

#### 3.6.2. STFNN vs Spatial IDW trên Thailand

#### 3.6.3. S5P contribution trên Thailand

#### 3.6.4. Điểm giống và khác giữa Korea và Thailand

### 3.7. Thảo luận

#### 3.7.1. STFNN hữu ích trong điều kiện nào

#### 3.7.2. Vì sao S5P point-feature chưa hiệu quả

#### 3.7.3. Ý nghĩa của residual formulation

#### 3.7.4. Hạn chế của đồ án

### 3.8. Demo hệ thống nếu có

#### 3.8.1. Mục tiêu demo

#### 3.8.2. Luồng suy luận tại một điểm chọn

#### 3.8.3. Trực quan hóa neighbor, IDW, STFNN correction

### 3.9. Kết luận chương

## KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

1. Kết luận chính
2. Đóng góp đạt được
3. Hạn chế
4. Hướng phát triển
