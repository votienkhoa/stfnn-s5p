# Sườn báo cáo đồ án

> Source of truth cho cấu trúc báo cáo. DOCX chỉ nên được tạo ở giai đoạn format cuối.
> Cấu trúc 3 chương + Mở đầu + Kết luận theo template ĐH Bách khoa Đà Nẵng.

## TÓM TẮT

> File `00a_tom_tat.md` — Tên đề tài, sinh viên, GVHD và 4 đoạn tóm tắt (bối cảnh, phương pháp, kết quả, đóng góp).

## LỜI NÓI ĐẦU

> File `00b_loi_noi_dau.md` — Bối cảnh ngắn, lý do chọn đề tài, cảm ơn GVHD và xin góp ý.

## DANH MỤC TỪ VIẾT TẮT

> File `00d_danh_muc_viet_tat.md` — Bảng 3 cột (viết tắt, tiếng Anh, tiếng Việt), sắp xếp alphabet.

## MỞ ĐẦU

> File `00c_mo_dau.md`.

1. Tổng quan đề tài
2. Mục đích thực hiện đề tài
3. Mục tiêu đề tài
4. Đối tượng và phạm vi đề tài
5. Phương pháp nghiên cứu
6. Cấu trúc đồ án tốt nghiệp

## CHƯƠNG 1: CƠ SỞ LÝ THUYẾT VÀ CÁC NGHIÊN CỨU LIÊN QUAN

> File `01_chuong_1_co_so_ly_thuyet.md`.

### Các phương pháp nền

#### Spatial IDW

#### Spatio-Temporal IDW

#### KNN và Random Forest cho bài toán nội suy

#### Hạn chế của các phương pháp truyền thống

### Học sâu cho dữ liệu không-thời gian

#### Dữ liệu trạm dưới dạng đồ thị

#### Graph Neural Networks và attention

#### Masked modeling và GraphMAE-style baseline

### Spatio-Temporal Field Neural Network

#### Mục tiêu và biểu diễn STFNN

##### STFNN trong khung Implicit Neural Representation

##### Hai góc nhìn: STF (global) và STG (local)

##### Hai thách thức và lý do học gradient

##### Biểu diễn trường và path integral

#### Pyramidal Inference: framework hợp nhất STF và STG

##### Mask reconstruction

##### Rủi ro mode collapse

#### Kiến trúc STFNN

##### Spatio-Temporal Encoding

##### Readout

##### RingEstimation

##### Neighbor Aggregation

#### Hàm mục tiêu và chẩn đoán curl

##### Reconstruction loss

##### Curl như chẩn đoán gradient-like

### Sentinel-5P TROPOMI

#### Tổng quan Sentinel-5P

#### Các sản phẩm sử dụng: CO, NO2, aerosol index, SO2

#### Cách sử dụng dữ liệu daily làm nền khí quyển

#### Hạn chế: missing, mây, column-vs-surface, độ lệch thời gian

### Chỉ số đánh giá

#### MAE

#### RMSE

#### MAPE và hạn chế với PM2.5 thấp

#### Phân tích sai số theo cặp và bootstrap

### Kết luận chương

## CHƯƠNG 2: PHƯƠNG PHÁP ĐỀ XUẤT

> File `02_chuong_2_phuong_phap_de_xuat.md`.

### Tổng quan hệ thống

### Thu thập và xây dựng dữ liệu

#### Nguồn dữ liệu (OpenAQ, Open-Meteo, GEE)

#### Xây dựng tensor `(T, N, C)`

#### Xử lý missing, chuẩn hóa và kiểm tra leakage

### Tái lập và điều chỉnh STFNN

#### Định dạng đầu vào và điều chỉnh schema

#### Monthly round-robin split

#### Cấu hình huấn luyện

### Tích hợp Sentinel-5P

#### S5P point-feature và broadcast theo ngày

#### Quantize-Embed S5P và hạn chế

### Biến thể Residual STFNN

#### Động cơ và Spatial IDW anchor

#### Công thức residual target và hạn chế

### Hệ baseline so sánh

#### Baseline tham chiếu (Global mean, Station mean, Persistence)

#### Baseline không gian (Spatial IDW, ST-IDW)

#### Baseline học máy và học sâu (KNN, Random Forest, GraphMAE-style)

### Khung chẩn đoán mô hình

#### Feature masking và component ablation

#### Attention visualization và probe model

#### Phân tích đóng góp của S5P

### Giao thức đánh giá

#### Split và tham số đánh giá

#### Metric và nguyên tắc so sánh

### Kết luận chương

## CHƯƠNG 3: TRIỂN KHAI VÀ ĐÁNH GIÁ

> File `03_chuong_3_trien_khai_danh_gia.md`.

### Môi trường triển khai

### Thống kê dữ liệu

#### Dataset Korea và Thailand

#### So sánh hai dataset và phân bố trạm

#### Mức độ thiếu của Sentinel-5P

### Kết quả chính trên Korea

#### Bảng so sánh baseline

#### STFNN baseline và Residual STFNN

#### So sánh với các baseline bổ sung

### Phân tích đóng góp của Sentinel-5P

#### Paired checkpoint và feature masking

#### Kết luận và nguyên nhân

### Chẩn đoán STFNN

#### Mode collapse và vai trò attention

#### Component ablation và attention visualization

### So sánh chéo với Thailand

#### Setup và kết quả STFNN trên Thailand

#### Đóng góp S5P và so sánh hai dataset

### Thảo luận

#### STFNN, S5P và residual formulation

#### Hạn chế của đồ án

### Đề xuất demo hệ thống (hướng mở rộng)

### Kết luận chương

## KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

> File `04_ket_luan.md`.

1. Kết luận chính
2. Đóng góp đạt được
3. Hạn chế
4. Hướng phát triển

## TÀI LIỆU THAM KHẢO

> File `99_references.md` — danh sách citation IEEE-style.

## PHỤ LỤC (nếu cần)

- A. Bảng đầy đủ kết quả mọi run
- B. Cấu hình hyperparameter chi tiết
- C. Mã giả các module STFNN
- D. Thông tin tái lập paper gốc
