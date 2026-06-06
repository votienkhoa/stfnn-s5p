# Chương 2. Phương Pháp Đề Xuất

## 2.1. Tổng Quan Hệ Thống

### 2.1.1. Mục Tiêu Bài Toán

Mục tiêu của đồ án là xây dựng và đánh giá một pipeline suy luận PM2.5 theo không gian dựa trên dữ liệu trạm quan trắc mặt đất, khí tượng và Sentinel-5P. Bài toán được thiết lập theo dạng **masked-station spatial PM2.5 inference**: tại một thời điểm, một phần trạm bị che giá trị PM2.5 và mô hình phải khôi phục giá trị tại các trạm này từ thông tin của các trạm còn quan sát được.

Thiết lập này phù hợp với các tình huống thực tế như trạm bị lỗi tạm thời, trạm chưa có đo đạc tại một thời điểm, hoặc cần ước lượng PM2.5 tại một vị trí dựa trên mạng lưới trạm xung quanh. Đồ án không xem đây là bài toán forecasting tương lai theo nghĩa dự đoán nhiều bước thời gian chưa xảy ra. Thay vào đó, trọng tâm là suy luận trường PM2.5 trong không gian tại các thời điểm có dữ liệu quan sát một phần.

Đầu vào của hệ thống gồm:

- Giá trị PM2.5 quan sát được tại các trạm không bị mask.
- Tọa độ và embedding không-thời gian của trạm.
- Dữ liệu khí tượng hourly.
- Dữ liệu Sentinel-5P daily được broadcast theo giờ.
- Các đặc trưng thời gian rời rạc như hour, weekday và wind direction bin.

Đầu ra là giá trị PM2.5 dự đoán tại các trạm bị mask hoặc tại vị trí truy vấn được biểu diễn tương tự một trạm mục tiêu.

### 2.1.2. Sơ Đồ Pipeline Tổng Thể

Quy trình tổng thể của đồ án gồm bảy bước chính:

```text
Raw data sources
-> Data preprocessing
-> Spatio-temporal tensor (T, N, C)
-> Train/validation/test split
-> Baseline evaluation
-> STFNN and residual STFNN training
-> Diagnostic analysis and cross-dataset discussion
```

Ở bước dữ liệu, PM2.5 được lấy từ OpenAQ, khí tượng được lấy từ Open-Meteo, còn Sentinel-5P được trích xuất qua Google Earth Engine. Các nguồn dữ liệu này được đồng bộ theo timestamp UTC và vị trí trạm, sau đó đóng gói thành tensor không-thời gian.

Ở bước mô hình, đồ án trước hết đánh giá các baseline như Spatial IDW, ST-IDW, KNN, Random Forest và GraphMAE-style. Sau đó, source STFNN gốc được điều chỉnh cho schema dữ liệu mới. Cuối cùng, biến thể Residual STFNN được triển khai để tách phần nội suy không gian cơ bản khỏi phần correction học được.

Ở bước chẩn đoán, đồ án dùng feature masking, component ablation và attention visualization để phân tích mô hình đang sử dụng nguồn thông tin nào. Cách tiếp cận này giúp báo cáo không chỉ đưa ra bảng kết quả, mà còn giải thích vì sao một số nguồn dữ liệu như Sentinel-5P chưa tạo cải thiện rõ ràng.

### 2.1.3. Thiết Lập Input/Output

Tensor dữ liệu có dạng:

```text
air_data: (T, N, C)
```

trong đó `T` là số timestamp, `N` là số trạm và `C` là số kênh. Với Korea, tensor chính có shape `(8760, 612, 16)`. Với Thailand, tensor có shape `(8784, 245, 16)`.

Mỗi sample huấn luyện được tạo bằng cách chọn một timestamp làm thời điểm truy vấn, xác định các trạm có dữ liệu hợp lệ, mask một phần trạm theo `mask_ratio`, và xây dựng neighbor set cho từng trạm bị mask. Neighbor set được lấy theo khoảng cách không gian và có thể mở rộng theo thời gian bằng `window` và `skip_step`.

Output của mô hình là PM2.5 dự đoán cho các trạm bị mask. Trong huấn luyện, loss được tính bằng sai số giữa dự đoán và PM2.5 thật tại các trạm này. Trong đánh giá, các metric chính là MAE và RMSE trên tập validation/test.

## 2.2. Thu Thập Và Xây Dựng Dữ Liệu

### 2.2.1. Dữ Liệu PM2.5 Từ OpenAQ

OpenAQ được sử dụng làm nguồn dữ liệu PM2.5 mặt đất. Pipeline crawl trạm trước hết xác định danh sách vị trí có dữ liệu PM2.5 trong vùng quan tâm, sau đó crawl measurements theo từng sensor/location trong khoảng thời gian mục tiêu. Với Korea, workflow chính nằm trong thư mục `pipeline/`, gồm các notebook crawl station, crawl measurement, thêm vệ tinh và build dataset.

Sau khi crawl, dữ liệu PM2.5 được đưa về lưới thời gian hourly UTC. Các timestamp không có quan sát được giữ là missing thay vì tự động nội suy, nhằm tránh đưa thông tin giả vào mô hình. Việc giữ missing là quan trọng vì mô hình cần học trong bối cảnh dữ liệu trạm không hoàn hảo, giống tình huống thực tế.

Các sensor hoặc location không có dữ liệu usable được loại khỏi tensor cuối. Tuy nhiên, audit data vẫn ghi nhận coverage để tránh việc đánh giá mô hình trên một tập trạm không rõ chất lượng.

### 2.2.2. Dữ Liệu Khí Tượng Từ Open-Meteo

Dữ liệu khí tượng được lấy từ Open-Meteo Archive theo tọa độ từng trạm. Các biến khí tượng chính gồm mưa, nhiệt độ, áp suất, độ ẩm và tốc độ gió. Những biến này có liên quan vật lý đến PM2.5: mưa có thể làm giảm bụi trong không khí, gió ảnh hưởng đến vận chuyển ô nhiễm, độ ẩm và nhiệt độ ảnh hưởng đến hình thành aerosol và điều kiện khuếch tán.

Khác với PM2.5, dữ liệu khí tượng trong pipeline hiện tại có coverage rất tốt và gần như không missing. Các biến khí tượng được đồng bộ theo timestamp hourly UTC để ghép trực tiếp vào tensor `(T, N, C)`.

### 2.2.3. Dữ Liệu Sentinel-5P Từ Google Earth Engine

Sentinel-5P được trích xuất qua Google Earth Engine. Đồ án sử dụng bốn sản phẩm:

- `COPERNICUS/S5P/OFFL/L3_CO`: CO column.
- `COPERNICUS/S5P/OFFL/L3_NO2`: NO2 column.
- `COPERNICUS/S5P/OFFL/L3_AER_AI`: absorbing aerosol index.
- `COPERNICUS/S5P/OFFL/L3_SO2`: SO2 column.

Với NO2, quality filtering được áp dụng theo `QA >= 0.75` khi band QA có sẵn hoặc tương ứng trong collection. Trong quá trình thực nghiệm, một số collection không có band `qa_value` như kỳ vọng; pipeline được điều chỉnh để không giả định cứng band này nếu sản phẩm không cung cấp.

Sentinel-5P có tần suất daily trong thiết lập này. Mỗi ngày, mỗi trạm nhận một giá trị cho từng sản phẩm nếu retrieval hợp lệ. Giá trị này được xem là atmospheric background trong ngày và broadcast cho 24 giờ tương ứng. Các giá trị thiếu được giữ là NaN ở raw tensor, sau đó được xử lý trong loader/model theo cấu hình cụ thể.

### 2.2.4. Xây Dựng Tensor Dữ Liệu Dạng `(T, N, C)`

Tensor final được thiết kế để tương thích với source STFNN nhưng vẫn phản ánh schema dữ liệu mới. Với Korea, slot map là:

| Slot | Feature |
|---:|---|
| 0 | `pm25` |
| 1 | `pm10_unused` |
| 2 | `s5p_co` |
| 3 | `s5p_no2` |
| 4 | `s5p_aai` |
| 5 | `s5p_so2` |
| 6 | `rain` |
| 7 | `temp` |
| 8 | `press` |
| 9 | `hum` |
| 10 | `ws` |
| 11 | `wind_dir` |
| 12 | `weather` |
| 13 | `hour` |
| 14 | `weekday` |
| 15 | `holiday` |

Slot `pm10_unused` là placeholder, không phải PM10 thật. Lý do giữ slot này là source STFNN gốc có một số giả định về số lượng/định vị feature, và việc giữ placeholder giúp giảm rủi ro lệch schema khi chuyển đổi dữ liệu.

Trong mô hình, các feature liên tục gồm placeholder và meteo; S5P có thể được xử lý bằng quantize-embed riêng. Các feature rời rạc gồm wind direction, weather, hour, weekday và holiday. Với Korea hiện tại, `weather` và `holiday` là hằng 0, vì vậy khi diễn giải kết quả discrete features cần hiểu tác động chủ yếu đến từ hour, weekday và wind direction.

### 2.2.5. Xử Lý Missing, Chuẩn Hóa Và Kiểm Tra Leakage

Missing được xử lý khác nhau tùy loại feature. PM2.5 missing dùng để xác định trạm/timestamp nào có thể tham gia sample. Các trạm bị mask trong sample không được dùng làm neighbor cho chính timestamp đó. S5P missing được giữ ở raw tensor và được đưa vào bucket riêng khi dùng Quantize-Embed, giúp mô hình phân biệt missing với giá trị thấp thật.

Chuẩn hóa feature cần tránh data leakage. Mean/std hoặc các ngưỡng quantile phải được fit trên train split, sau đó áp dụng cho validation/test. Nếu fit trên toàn bộ dữ liệu, thông tin từ validation/test sẽ rò rỉ vào preprocessing, làm kết quả đánh giá lạc quan hơn.

Với windowed sample, cần đảm bảo sample thuộc train/validation/test không vượt qua ranh giới split theo cách dùng dữ liệu tương lai của split khác. Trong notebook hiện tại, sample index được filter theo window để giảm rủi ro leakage. Đây là điểm quan trọng vì STFNN dùng nhiều lát thời gian cho mỗi sample.

## 2.3. Tái Lập Và Điều Chỉnh STFNN

### 2.3.1. Input Format Của Source STFNN Gốc

Source STFNN gốc kỳ vọng dữ liệu dạng tensor với các feature liên tục, rời rạc, embedding không-thời gian và label PM2.5. Mỗi sample gồm target station, neighbor stations, mask index, data index và ma trận khoảng cách. Mô hình dùng các thông tin này để tạo query representation, neighbor representation, ước lượng giá trị target từ neighbor và tổng hợp bằng attention.

Trong source gốc, lớp bao STNeVF chịu trách nhiệm tách input thành query, neighbor, feature và label trước khi đưa vào backbone PyramidalInference. Vì vậy, converter dữ liệu phải bảo đảm các slot trong tensor khớp với cách lớp này đọc dữ liệu; nếu không, mô hình có thể chạy nhưng ý nghĩa feature bị lệch.

Khi áp dụng source này cho dữ liệu Korea/Thailand, thách thức chính là schema feature không hoàn toàn giống paper gốc. Vì vậy cần converter để đưa dữ liệu crawled về format mà source expect, đồng thời sửa những chỗ hard-code trong source/notebook để dùng `cont_feat_dim`, discrete index và S5P config linh hoạt hơn.

### 2.3.2. Điều Chỉnh Schema Cho Dữ Liệu Korea/Thailand

Schema Korea và Thailand đều được đưa về 16 slot để thống nhất. Các slot PM2.5, S5P, meteo và discrete được giữ cùng vị trí logic. Điều này giúp notebook training và evaluation dùng chung cấu trúc, giảm rủi ro nhầm feature khi chuyển dataset.

Điểm khác biệt quan trọng là Korea dùng `pm10_unused` placeholder, còn một số tên từ Thailand cũ có thể ghi là `pm10` do format ban đầu. Trong báo cáo và code hiện tại, slot này phải được hiểu là placeholder nếu không có PM10 thật.

Các index discrete được kiểm tra để tránh double-offset. Với Korea, `hour` nằm trong `0..23`, `weekday` trong `0..6`, và `wind_dir` trong `0..24`. Đây là điều kiện cần để embedding rời rạc hoạt động đúng, tránh việc nhiều giá trị bị clamp vào cùng bucket.

### 2.3.3. Monthly Round-Robin Split

Dữ liệu PM2.5 có tính mùa vụ rõ rệt. Nếu chia train/validation/test tuần tự theo thời gian, một split có thể chứa mùa ô nhiễm khác biệt so với split còn lại, làm đánh giá bị lệch. Vì vậy đồ án dùng monthly round-robin split: các tháng được phân bổ luân phiên vào train, validation và test để mỗi split có đại diện từ nhiều thời đoạn trong năm.

Mục tiêu của split này không phải mô phỏng forecasting tương lai, mà để đánh giá spatial inference trong điều kiện giảm lệch mùa vụ. Đây là lựa chọn phù hợp với mục tiêu chính của đồ án: so sánh mô hình trong bài toán khôi phục trạm bị mask, không phải dự báo thời gian tương lai.

[CHECK] Trước bản nộp cuối cần đảm bảo mọi notebook benchmark dùng cùng split và cùng mask protocol. Hiện có điểm mâu thuẫn giữa Spatial IDW trong baseline table và R0 Spatial IDW trong feature-mask eval.

### 2.3.4. Cấu Hình Huấn Luyện

Cấu hình chính kế thừa từ source STFNN và các notebook hiện tại:

| Tham số | Ý nghĩa |
|---|---|
| `window` | Số lát thời gian lịch sử được dùng trong neighbor set |
| `skip_step` | Khoảng cách giữa các lát thời gian trong window |
| `k_top` | Số neighbor gần nhất được chọn |
| `mask_ratio` | Tỉ lệ trạm hợp lệ bị mask trong mỗi sample |
| `batch_size` | Số sample trong một batch |
| `epochs` | Số epoch huấn luyện |
| `lr` | Learning rate ban đầu |

Trong các thí nghiệm chính, `k_top=6` được giữ theo paper/source STFNN. `window` và `skip_step` được thử nghiệm ở một số cấu hình, nhưng báo cáo chính tập trung vào cấu hình đã dùng trong checkpoint final. Training sử dụng Adam optimizer và mixed precision khi chạy trên CUDA.

## 2.4. Tích Hợp Sentinel-5P

### 2.4.1. S5P Dưới Dạng Point Feature Theo Trạm

Cách tích hợp S5P cơ bản là lấy giá trị vệ tinh tại tọa độ từng trạm, sau đó đưa vào tensor như feature của trạm đó. Đây là lựa chọn đơn giản, dễ tái lập và phù hợp với cấu trúc input của STFNN, nơi mỗi node/trạm có một vector feature.

Với cách này, S5P không được xử lý như ảnh hoặc trường raster đầy đủ. Mỗi trạm chỉ nhận bốn giá trị tương ứng với CO, NO2, AAI và SO2. Thiết kế này giúp tích hợp nhanh vào source STFNN nhưng cũng có hạn chế: nó bỏ qua cấu trúc không gian liên tục của trường vệ tinh.

### 2.4.2. Daily Feature Broadcast Cho Dữ Liệu Hourly

Dữ liệu PM2.5 và khí tượng được tổ chức theo giờ, trong khi S5P trong pipeline hiện tại là daily. Để đồng bộ, giá trị S5P của một ngày được broadcast cho toàn bộ 24 giờ trong ngày đó. Đây là cách xem S5P như atmospheric background của ngày.

Giả định này hợp lý ở mức bước đầu vì nhiều sản phẩm vệ tinh không nhằm mô tả dao động theo từng giờ. Tuy nhiên, nó cũng giới hạn khả năng giải thích biến động PM2.5 hourly. Do đó, nếu S5P không cải thiện rõ ràng, một nguyên nhân có thể là temporal resolution của S5P chưa đủ gần với mục tiêu hourly.

### 2.4.3. Quantize-Embed S5P

Ngoài cách đưa S5P như continuous feature, đồ án triển khai Quantize-Embed S5P. Ý tưởng là rời rạc hóa từng channel S5P theo các quantile tính từ train split, sau đó đưa bucket ID qua embedding. Missing S5P được đưa vào một bucket riêng.

Cách này có ba lợi ích. Thứ nhất, nó giảm nhạy với scale tuyệt đối khác nhau giữa các sản phẩm S5P. Thứ hai, nó cho phép mô hình học biểu diễn riêng cho missing thay vì nhầm missing với giá trị 0. Thứ ba, nó tránh giả định quan hệ tuyến tính giữa S5P và PM2.5.

Tuy nhiên, Quantize-Embed không đảm bảo S5P sẽ có ích. Nếu signal giữa S5P point-feature và PM2.5 mặt đất yếu, hoặc mô hình vẫn ưu tiên neighbor PM2.5, embedding S5P vẫn có thể bị bỏ qua. Kết quả Chương 3 cho thấy điều này đã xảy ra trong các checkpoint hiện tại.

### 2.4.4. Các Hạn Chế Kỳ Vọng Của Cách Tích Hợp Này

Cách tích hợp S5P hiện tại có các hạn chế được dự đoán trước:

- Point feature tại trạm không khai thác field vệ tinh đầy đủ.
- Daily broadcast làm mất biến động trong ngày.
- Column density không tương đương trực tiếp với PM2.5 mặt đất.
- Missing rate của một số sản phẩm cao.
- Feature path của STFNN có thể yếu, khiến S5P không được sử dụng dù có signal.

Vì vậy, mục tiêu của đồ án không phải khẳng định chắc chắn S5P sẽ cải thiện mô hình, mà là đánh giá nghiêm túc cách tích hợp S5P đơn giản này và phân tích nguyên nhân nếu nó không hiệu quả.

## 2.5. Biến Thể Residual STFNN

### 2.5.1. Động Cơ

Trong các thí nghiệm ban đầu, STFNN có xu hướng dựa mạnh vào neighbor PM2.5 và learned attention, trong khi feature path đóng góp yếu. Khi mô hình phải học toàn bộ giá trị PM2.5 từ đầu, nó có thể chọn chiến lược dễ nhất: học một dạng weighted average của neighbor label. Điều này làm các feature ngoại sinh như meteo hoặc S5P khó tạo ảnh hưởng.

Residual STFNN được đề xuất để giảm vấn đề này. Thay vì học toàn bộ PM2.5, mô hình bắt đầu từ một baseline không gian mạnh là Spatial IDW, sau đó học phần correction còn lại.

### 2.5.2. Spatial IDW Anchor

Spatial IDW anchor được tính từ neighbor PM2.5 tại thời điểm hiện tại:

```text
idw(q) = sum_i w_i y_i
```

trong đó `w_i` là trọng số nghịch đảo khoảng cách đã chuẩn hóa. Anchor này cung cấp một dự đoán ban đầu hợp lý và không cần huấn luyện. Nếu mô hình correction học được bằng 0, residual model vẫn không tệ hơn nhiều so với IDW anchor trong cùng protocol.

[CHECK] Do hiện có hai số Spatial IDW khác nhau giữa benchmark notebook và feature-mask notebook, cần thống nhất protocol IDW trước khi dùng anchor-vs-baseline như kết luận định lượng cuối.

### 2.5.3. Công Thức Residual Target

Residual STFNN dự đoán theo dạng:

```text
y_hat = idw_anchor + correction_theta(x)
```

trong đó `x` gồm embedding không-thời gian, feature khí tượng, S5P và thông tin neighbor. Mục tiêu huấn luyện tương đương học phần sai lệch:

```text
residual = y_true - idw_anchor
```

Trong implementation hiện tại, mô hình vẫn xuất ra dự đoán PM2.5 cuối, nhưng kiến trúc được tổ chức để Spatial IDW đóng vai trò điểm tựa và phần neural network học correction.

### 2.5.4. Kỳ Vọng: Ép Mô Hình Học Correction Thay Vì Học Lại Toàn Bộ Nội Suy

Kỳ vọng của residual formulation là làm bài toán học dễ hơn và buộc feature path có cơ hội đóng góp vào phần sai lệch so với IDW. Nếu IDW đã giải thích phần lớn tín hiệu không gian, các feature như khí tượng, thời gian hoặc S5P chỉ cần giúp sửa những trường hợp IDW sai.

Kết quả hiện tại cho thấy residual target cải thiện nhẹ so với STFNN baseline. Tuy nhiên, cải thiện này không đến từ S5P trong các thí nghiệm with/without S5P. Do đó, residual formulation được xem là đóng góp kiến trúc/thực nghiệm có giá trị hơn cách ghép S5P point-feature đơn giản.

## 2.6. Hệ Baseline So Sánh

### 2.6.1. Global Mean, Station Mean

Global mean dự đoán mọi query bằng trung bình PM2.5 trên train split. Station mean dự đoán bằng trung bình lịch sử của từng trạm nếu có. Hai baseline này đơn giản nhưng quan trọng vì chúng cho biết mức lỗi khi không khai thác cấu trúc không gian tức thời.

Trong kết quả Korea, hai baseline này kém xa Spatial IDW và STFNN, xác nhận rằng spatial structure tại từng timestamp là thông tin quan trọng.

### 2.6.2. Spatial IDW Và ST-IDW

Spatial IDW là baseline chính cho spatial inference. Nó dùng PM2.5 của các trạm lân cận tại cùng timestamp và trọng số nghịch đảo khoảng cách. ST-IDW mở rộng bằng cách dùng thêm các lát thời gian lịch sử theo `window` và `skip_step`.

Hai baseline này trực tiếp liên quan đến STFNN vì STFNN cũng dựa trên neighbor set không-thời gian. Nếu STFNN vượt IDW, mô hình có thể đã học được trọng số neighbor tốt hơn heuristic khoảng cách. Nếu STFNN không vượt IDW, cần xem xét khả năng model collapse về nội suy đơn giản.

### 2.6.3. Persistence Như Autoregressive Reference

Persistence dự đoán PM2.5 hiện tại bằng giá trị PM2.5 quá khứ gần nhất của cùng trạm. Đây là baseline rất mạnh nếu lịch sử cùng trạm có sẵn. Tuy nhiên, nó không apples-to-apples với bài toán chọn vị trí bất kỳ hoặc trạm chưa quan sát, vì nó sử dụng thông tin lịch sử của chính target station.

Do đó, trong báo cáo, Persistence được xem là autoregressive reference. Nó cho biết temporal signal mạnh đến mức nào, nhưng không được dùng làm baseline chính để kết luận mô hình spatial inference có tốt hay không.

### 2.6.4. KNN, Random Forest

KNN và Random Forest được triển khai để so sánh với các phương pháp học máy truyền thống. KNN dùng trung bình của các neighbor gần nhất, trong khi Random Forest học mapping từ feature thủ công như neighbor PM2.5, khoảng cách, tọa độ và covariate sang PM2.5 target.

Hai baseline này giúp kiểm tra STFNN có thật sự cần kiến trúc neural field/attention hay chỉ cần một mô hình classical ML đơn giản. Kết quả Korea cho thấy chúng chưa vượt STFNN trong protocol hiện tại.

### 2.6.5. GraphMAE-style Masked Autoencoder

GraphMAE-style baseline được đưa vào vì bài toán có cùng tinh thần masked node reconstruction. Mô hình này mask một phần node và học khôi phục giá trị từ graph/neighborhood representation. Trong đồ án, baseline này là một phiên bản tự triển khai gọn, không phải reproduction chính thức của GraphMAE.

Vai trò của GraphMAE-style là tạo một đối chứng deep graph đơn giản. Nếu STFNN vượt GraphMAE-style, điều này ủng hộ việc dùng kiến trúc chuyên biệt cho trường không-thời gian thay vì masked autoencoder chung.

## 2.7. Khung Chẩn Đoán Mô Hình

### 2.7.1. Feature Masking

Feature masking kiểm tra độ nhạy của checkpoint bằng cách tắt từng nhóm feature ở inference time. Các nhóm chính gồm S5P, meteo, discrete/time và placeholder PM10. Nếu bỏ một nhóm feature mà MAE gần như không đổi, có thể suy luận checkpoint không phụ thuộc mạnh vào nhóm đó.

Cần lưu ý feature masking không tương đương train-from-scratch ablation. Nó cho biết checkpoint đã train đang dùng feature nào, nhưng không chứng minh nếu train lại từ đầu với feature đó thì kết quả sẽ ra sao.

### 2.7.2. Component Ablation

Component ablation can thiệp vào các phần của mô hình như feature path và attention path. Ví dụ, có thể tắt feature-estimation path, thay learned attention bằng uniform attention hoặc IDW-style attention, hoặc so sánh chế độ dynamic graph với trọng số dựa trên khoảng cách. Mục tiêu là xác định thành phần nào thật sự tạo ra cải thiện.

Trong đồ án, component ablation giúp phát hiện feature path yếu/mode-collapsed, còn attention path đóng vai trò quan trọng hơn.

### 2.7.3. Attention Visualization

Attention visualization giúp quan sát mô hình đang chọn neighbor nào, trọng số có tập trung vào neighbor gần nhất hay không, và có khác IDW không. Đây là phân tích hỗ trợ để giải thích vì sao STFNN có thể vượt hoặc không vượt Spatial IDW trên từng dataset.

Các hình attention không thay thế metric định lượng, nhưng giúp báo cáo dễ bảo vệ hơn vì mô hình không còn là hộp đen hoàn toàn.

### 2.7.4. Phân Tích Đóng Góp Của S5P

Đóng góp của S5P được đánh giá bằng nhiều góc:

- So sánh checkpoint residual with S5P và without S5P.
- Mask S5P ở inference time.
- Kiểm tra S5P-only trong feature masking.
- So sánh pattern giữa Korea và Thailand.

Cách kết hợp nhiều phân tích giúp tránh kết luận vội từ một run đơn lẻ. Nếu tất cả đều cho thấy S5P không tạo cải thiện đáng kể, kết luận negative result sẽ đáng tin hơn.

## 2.8. Giao Thức Đánh Giá

### 2.8.1. Train/Validation/Test Split

Dữ liệu được chia theo monthly round-robin để giảm lệch mùa vụ giữa train, validation và test. Split theo tháng phù hợp với mục tiêu spatial inference vì mỗi split có đại diện từ nhiều giai đoạn trong năm thay vì chỉ một đoạn thời gian liên tục.

Train split dùng để fit normalizer và train model. Validation dùng để chọn checkpoint/best epoch. Test dùng để báo cáo kết quả cuối.

### 2.8.2. Mask Ratio, k_top, Window, Skip_step

Các tham số chính gồm:

| Tham số | Vai trò |
|---|---|
| `mask_ratio` | Tỉ lệ trạm hợp lệ bị che trong mỗi sample |
| `k_top` | Số neighbor gần nhất dùng cho mỗi target |
| `window` | Số lát thời gian lịch sử trong sample |
| `skip_step` | Khoảng cách giữa các lát thời gian |

Trong phần lớn thí nghiệm chính, `mask_ratio=0.5` và `k_top=6`. `window` và `skip_step` ảnh hưởng đến độ dài lịch sử nhìn lại. `skip_step` càng lớn thì sample nhìn xa hơn nhưng giảm độ phân giải thời gian của lịch sử; `skip_step` nhỏ giữ lịch sử dày hơn nhưng có thể tăng chi phí tính toán.

### 2.8.3. Các Metric Chính

Metric chính là MAE vì dễ diễn giải và ổn định hơn với outlier. RMSE được báo cáo để phản ánh lỗi lớn. MAPE được giữ nếu có nhưng không dùng để xếp hạng chính vì PM2.5 có thể rất thấp hoặc bằng 0.

Khi so sánh các chênh lệch rất nhỏ, đặc biệt với S5P, cần ưu tiên paired error analysis hoặc bootstrap nếu có thời gian. Nếu chưa có kiểm định, các delta rất nhỏ phải được diễn giải là không đáng kể.

### 2.8.4. Nguyên Tắc So Sánh Công Bằng

Để so sánh công bằng, các mô hình cần dùng cùng split, cùng mask ratio, cùng query set và cùng metric. Các baseline không dùng cùng giả định phải được ghi rõ vai trò. Ví dụ, Persistence dùng lịch sử của chính target station nên chỉ là autoregressive reference, không phải baseline chính cho arbitrary-location spatial inference.

Các smoke run chỉ dùng để kiểm tra code, không được đưa vào bảng kết quả. Các experiment exploratory như S5P gradient prior hoặc QA-mask chỉ nên đưa vào appendix nếu không có kết quả chính thức đủ mạnh.

## 2.9. Kết Luận Chương

Chương này đã mô tả phương pháp triển khai của đồ án: xây dựng dữ liệu PM2.5-khí tượng-Sentinel-5P thành tensor không-thời gian, điều chỉnh STFNN cho schema mới, tích hợp S5P, đề xuất residual target, xây dựng hệ baseline và thiết kế khung chẩn đoán. Chương 3 sẽ trình bày kết quả thực nghiệm trên Korea và Thailand, đồng thời phân tích liệu STFNN và Sentinel-5P có mang lại cải thiện thực sự trong bài toán spatial PM2.5 inference hay không.
