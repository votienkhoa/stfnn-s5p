# Phương pháp đề xuất

## Tổng quan hệ thống

Đồ án xác định bài toán là suy luận PM2.5 theo không gian, cụ thể là khôi phục trạm bị che theo thiết lập **masked-station spatial PM2.5 inference**. Tại thời điểm $t$, mạng lưới có $N$ trạm quan trắc; một tập con là quan sát được, phần còn lại bị che giá trị PM2.5. Mục tiêu là dự đoán PM2.5 tại các trạm bị che, dựa trên giá trị của các trạm còn quan sát, thông tin vị trí, đặc trưng thời gian, khí tượng và các dữ liệu phụ trợ khác. Gọi $\mathcal{V}$ là tập các trạm, $\mathcal{V}_{obs}(t)$ là tập trạm quan sát được tại thời điểm $t$, và $\mathcal{V}_{tar}(t)$ là tập trạm mục tiêu cần dự đoán; với mỗi trạm mục tiêu $v \in \mathcal{V}_{tar}(t)$, mô hình ước lượng:

$$
\hat{y}_{v,t} = f\left(\{y_{u,t}, \mathbf{x}_{u,t}, \mathbf{s}_u\}_{u \in \mathcal{V}_{obs}(t)}, \mathbf{x}_{v,t}, \mathbf{s}_v, t\right), \tag{2.1}
$$

trong đó $f(\cdot)$ là hàm suy luận mà mô hình học được từ dữ liệu, $y_{u,t}$ là PM2.5 tại trạm quan sát $u$, $\mathbf{x}_{u,t}$ là vector đặc trưng phụ trợ (khí tượng, vệ tinh, đặc trưng rời rạc), $\mathbf{s}_u$ là tọa độ không gian của trạm $u$, và $\hat{y}_{v,t}$ là giá trị PM2.5 cần suy luận tại trạm mục tiêu $v$. Khác với bài toán forecasting (dự đoán giá trị tương lai từ chuỗi lịch sử), trọng tâm ở đây là suy luận trường PM2.5 tại một thời điểm khi quan sát không đầy đủ; thông tin lịch sử vẫn được dùng qua cửa sổ thời gian nhưng mục tiêu chính là khôi phục giá trị tại các vị trí bị thiếu.

Đồ án triển khai pipeline suy luận PM2.5 dựa trên dữ liệu trạm quan trắc mặt đất, khí tượng và Sentinel-5P. Tại một thời điểm truy vấn, một tập trạm hợp lệ được chọn ngẫu nhiên làm target và bị mask: mô hình không nhận PM2.5 của các trạm này tại timestamp truy vấn. Đồng thời, các trạm bị mask được loại khỏi neighbor set trong toàn bộ cửa sổ thời gian `window + 1` của sample, tránh trường hợp mô hình thấy nhãn target qua các lát lịch sử. Metric MAE/RMSE được tính chỉ trên các target bị mask, phản ánh đúng bài toán khôi phục trạm bị che.

Thiết lập này phù hợp với các tình huống thực tế: trạm bị lỗi tạm thời, trạm chưa có đo đạc tại một thời điểm, hoặc cần ước lượng PM2.5 tại một vị trí dựa trên mạng lưới trạm xung quanh. Đồ án không xem đây là bài toán forecasting tương lai. Trọng tâm là suy luận trường PM2.5 trong không gian tại các thời điểm có dữ liệu quan sát một phần.

Đầu vào của hệ thống gồm:

- Giá trị PM2.5 quan sát được tại các trạm không bị mask.
- Tọa độ và embedding không-thời gian của trạm.
- Dữ liệu khí tượng hourly.
- Dữ liệu Sentinel-5P daily broadcast theo giờ.
- Các đặc trưng rời rạc: wind direction bin, weather, hour, weekday, holiday.

Đầu ra là giá trị PM2.5 dự đoán tại các trạm bị mask. Trong thực nghiệm, truy vấn được mô phỏng bằng cách che các trạm có thật. Suy luận tại một điểm bất kỳ ngoài lưới trạm cần xây dựng thêm đặc trưng, khí tượng và S5P cho điểm đó.

Quy trình tổng thể gồm bảy bước chính, được minh họa trong Hình 2.1.

![Hình 2.1. Pipeline tổng thể của đồ án, từ nguồn dữ liệu thô đến đánh giá và chẩn đoán.](../figures/pipeline_overview.png)

Mô tả flow:

```text
Raw data sources
-> Data preprocessing
-> Spatio-temporal tensor (T, N, C)
-> Train/validation/test split
-> Baseline evaluation
-> STFNN and residual STFNN training
-> Diagnostic analysis and cross-dataset discussion
```

Ở bước dữ liệu, PM2.5 lấy từ OpenAQ [20], khí tượng từ Open-Meteo [21], còn Sentinel-5P trích xuất qua Google Earth Engine [22]. Các nguồn dữ liệu này được đồng bộ theo timestamp UTC và vị trí trạm, sau đó đóng gói thành tensor không-thời gian.

Ở bước mô hình, đồ án đánh giá các baseline gồm Spatial IDW (xem 1.1.1), ST-IDW (1.1.2), KNN, Random Forest (1.1.3) và GraphMAE-style (1.2.3). Sau đó, mã nguồn STFNN gốc được điều chỉnh cho schema dữ liệu mới. Cuối cùng, biến thể Residual STFNN tách phần nội suy không gian cơ bản khỏi phần correction học được.

Ở bước chẩn đoán, đồ án dùng feature masking, component ablation, attention visualization và probe model để phân tích mô hình đang sử dụng nguồn thông tin nào. Cách tiếp cận này giúp báo cáo không chỉ đưa ra bảng kết quả, mà còn giải thích vì sao một số nguồn dữ liệu như Sentinel-5P chưa tạo cải thiện rõ ràng.

Phần còn lại của mục này mô tả chi tiết cấu trúc tensor đầu vào và cách hình thành mỗi sample huấn luyện. Tensor dữ liệu có dạng `(T, N, C)`, trong đó `T` là số timestamp, `N` là số trạm và `C` là số kênh. Với Korea, tensor chính có shape `(8760, 612, 16)`. Với Thailand, tensor có shape `(8784, 245, 16)`.

Mỗi sample huấn luyện được tạo theo bốn bước. Đầu tiên, chọn một timestamp làm thời điểm truy vấn. Tiếp theo, xác định các trạm có dữ liệu hợp lệ tại timestamp đó. Sau đó, mask một phần trạm theo tham số `mask_ratio`. Cuối cùng, xây dựng neighbor set cho từng trạm bị mask: neighbor set chọn theo khoảng cách không gian trên `window + 1` lát thời gian (gồm lát truy vấn hiện tại và `window` lát lịch sử cách nhau `skip_step`); các trạm bị mask không xuất hiện trong neighbor set của bất kỳ lát nào.

Trong huấn luyện, hàm mục tiêu là tổ hợp tuyến tính của MSE trên các trạm bị mask và MSE trên các trạm không bị mask của sample, với trọng số ưu tiên phần mask (chi tiết ở 2.3.3). Trong validation/test, MAE và RMSE chỉ tính trên các trạm bị mask để phản ánh đúng bài toán khôi phục trạm bị che.

## Thu thập và xây dựng dữ liệu

### Nguồn dữ liệu (OpenAQ, Open-Meteo, GEE)

Đồ án sử dụng ba nguồn dữ liệu chính: OpenAQ cho PM2.5 mặt đất, Open-Meteo cho khí tượng, và Google Earth Engine cho các sản phẩm Sentinel-5P.

**OpenAQ**

OpenAQ [20] là nguồn dữ liệu PM2.5 mặt đất chính. Pipeline thu thập trạm trước hết xác định danh sách vị trí có dữ liệu PM2.5 trong vùng quan tâm, sau đó tải các bản đo theo từng sensor/location trong khoảng thời gian mục tiêu. Sau khi thu thập, dữ liệu PM2.5 được đưa về lưới thời gian hourly UTC. Các timestamp không có quan sát được giữ là missing thay vì tự động nội suy. Việc giữ missing là cần thiết: nó tránh đưa thông tin giả vào mô hình và phản ánh đúng tình huống thực tế khi mạng quan trắc không hoàn hảo. Các sensor hoặc location không có dữ liệu usable bị loại khỏi tensor cuối. Audit data ghi nhận coverage để tránh đánh giá mô hình trên một tập trạm không rõ chất lượng.

**Open-Meteo**

Dữ liệu khí tượng được lấy từ Open-Meteo Archive [21] theo tọa độ từng trạm. Các biến khí tượng chính gồm mưa, nhiệt độ, áp suất, độ ẩm và tốc độ gió. Những biến này có liên quan vật lý đến PM2.5: mưa làm giảm bụi trong không khí, gió ảnh hưởng đến vận chuyển ô nhiễm, độ ẩm và nhiệt độ ảnh hưởng đến hình thành aerosol và điều kiện khuếch tán. Khác với PM2.5, dữ liệu khí tượng trong pipeline hiện tại có coverage cao và gần như không missing. Các biến khí tượng được đồng bộ theo timestamp hourly UTC để ghép trực tiếp vào tensor `(T, N, C)`.

**Google Earth Engine và Sentinel-5P**

Sentinel-5P [14] được trích xuất qua Google Earth Engine [22]. Đồ án sử dụng bốn sản phẩm theo Bảng 2.1.

**Bảng 2.1.** Bốn sản phẩm Sentinel-5P sử dụng trong đồ án.

| Sản phẩm | GEE Collection ID |
|---|---|
| CO column | `COPERNICUS/S5P/OFFL/L3_CO` |
| NO2 column | `COPERNICUS/S5P/OFFL/L3_NO2` |
| Absorbing aerosol index | `COPERNICUS/S5P/OFFL/L3_AER_AI` |
| SO2 column | `COPERNICUS/S5P/OFFL/L3_SO2` |

Pipeline Korea hiện tại không áp dụng quality filtering trực tiếp bằng `qa_value`. Notebook trích xuất từng band sản phẩm tại tọa độ trạm; các retrieval không có giá trị được giữ là missing. Cách làm này tránh giả định sai về sự tồn tại của band QA trong từng collection, đồng thời làm chất lượng S5P phụ thuộc vào dữ liệu L3 OFFL đã được Google Earth Engine cung cấp.

Sentinel-5P có tần suất daily trong thiết lập này. Khi một trạm có nhiều ảnh hợp lệ trong cùng ngày, pipeline lấy trung bình theo `location_id`, `date` và `product`. Mỗi ngày, mỗi trạm nhận một giá trị cho từng sản phẩm nếu retrieval hợp lệ. Giá trị này được xem là atmospheric background trong ngày và broadcast cho 24 giờ tương ứng. Các giá trị thiếu được giữ là NaN ở raw tensor, sau đó được xử lý trong loader/model theo cấu hình cụ thể.

### Xây dựng tensor (T, N, C)

Tensor final được thiết kế để tương thích với mã nguồn STFNN gốc [10] nhưng vẫn phản ánh schema dữ liệu mới. Với Korea, layout 16 kênh được trình bày ở Bảng 2.2.

**Bảng 2.2.** Layout 16 kênh của tensor `(T, N, C)` cho dataset Korea, nhóm theo loại đặc trưng.

| Nhóm | Slot | Feature |
|---|---:|---|
| Label | 0 | `pm25` |
| Placeholder | 1 | `pm10_unused` |
| S5P raw channels | 2–5 | `s5p_co`, `s5p_no2`, `s5p_aai`, `s5p_so2` |
| Meteo (continuous) | 6–10 | `rain`, `temp`, `press`, `hum`, `ws` |
| Discrete | 11–15 | `wind_dir`, `weather`, `hour`, `weekday`, `holiday` |

Slot `pm10_unused` là placeholder, không phải PM10 thật. Lý do giữ slot: pipeline Thailand (pipeline giai đoạn đầu) ban đầu đặt PM10 ở slot 1; giữ vị trí giúp chuyển port code và config giữa hai dataset mà không phải sửa nhiều index. Với Korea, slot này chứa NaN và bị bỏ qua trong các thí nghiệm chính.

Bốn slot S5P (2–5) được lưu dạng giá trị thô (column density hoặc aerosol index), nhưng không đưa trực tiếp vào Readout như đặc trưng liên tục trong Residual + Quantize-Embed. Loader rời rạc hóa các giá trị này qua quantile binning trước khi vào mô hình (xem 2.4.2). Các đặc trưng rời rạc gồm wind direction, weather, hour, weekday và holiday. Với Korea hiện tại, `weather` và `holiday` là hằng 0; tác động của nhánh discrete đến từ hour, weekday và wind direction.

### Xử lý missing, chuẩn hóa và kiểm tra leakage

Missing được xử lý khác nhau tùy loại feature. PM2.5 missing dùng để xác định trạm/timestamp nào tham gia sample. Các trạm bị mask trong sample không được dùng làm neighbor trong toàn bộ cửa sổ không-thời gian của sample đó. S5P missing được giữ ở tensor thô và đưa vào bucket riêng khi dùng Quantize-Embed (2.4.2), giúp mô hình phân biệt missing với giá trị thấp thật.

Chuẩn hóa feature cần tránh data leakage. Mean/std hoặc các ngưỡng quantile phải fit trên train split, sau đó áp dụng cho validation/test. Nếu fit trên toàn bộ dữ liệu, thông tin từ validation/test rò rỉ vào preprocessing, làm kết quả đánh giá lạc quan hơn thực tế.

Với windowed sample, mọi lát thời gian của một sample phải nằm trong cùng split. Cụ thể, một sample tại timestamp $t$ chỉ hợp lệ khi toàn bộ các lát $t - i \cdot \text{skip\_step}$ với $i = 0, 1, \ldots, \text{window}$ nằm trong cùng split và trong bounds của time index. Sample bị loại nếu có lát rơi vào split khác hoặc vượt bounds. Đây là điều kiện quan trọng vì STFNN dùng nhiều lát thời gian cho mỗi sample.

## Tái lập và điều chỉnh STFNN

### Định dạng đầu vào và điều chỉnh schema

Mã nguồn STFNN gốc [10] kỳ vọng dữ liệu dạng tensor gồm đặc trưng liên tục, đặc trưng rời rạc và nhãn PM2.5. Tensor thô `(T, N, C)` được dataset loader chuyển thành các thành phần sample: `stat` (thông tin target), `ngb` (dữ liệu neighbor), `mask_index`, `data_index` và `dist` (ma trận khoảng cách). Embedding không-thời gian không nằm sẵn trong tensor thô; mô hình tạo embedding này từ tọa độ và time index trong quá trình forward (xem 1.3.3.1).

Lớp adapter trong mã nguồn của bài báo STFNN [10] chủ yếu thực hiện cắt lát và tổ chức đầu vào cho backbone Pyramidal Inference (xem 1.3.2): nó tách tensor thành query, neighbor, đặc trưng và nhãn theo schema cố định, không biến đổi ý nghĩa đặc trưng. Bộ chuyển đổi dữ liệu của đồ án cần đảm bảo các slot trong tensor khớp với cách adapter đọc dữ liệu; nếu lệch, mô hình vẫn chạy được nhưng ý nghĩa đặc trưng bị sai.

Khi áp dụng mã nguồn này cho dữ liệu Korea/Thailand, thách thức chính là schema đặc trưng không hoàn toàn giống bài báo gốc. Cần bộ chuyển đổi đưa dữ liệu đã thu thập về định dạng đầu vào mà mã nguồn yêu cầu, đồng thời sửa các giá trị cố định cứng (hard-coded) trong mã nguồn/notebook để dùng `cont_feat_dim`, chỉ số discrete và S5P config linh hoạt hơn.

Schema cụ thể của hai dataset được điều chỉnh như sau. Korea và Thailand đều được đưa về tensor 16 slot gồm PM2.5, placeholder, S5P, khí tượng và đặc trưng rời rạc. Hai dataset có lịch sử pipeline khác nhau: Korea sử dụng pipeline mới được xây dựng cho đồ án này, còn Thailand là pipeline thu thập ở giai đoạn đầu trước khi đồ án chuyển trọng tâm sang Korea (chi tiết thống kê dữ liệu của hai dataset xem ở Chương 3.2).

Một hệ quả thực tế là thứ tự S5P không giống nhau giữa hai dataset: Korea dùng `CO, NO2, AAI, SO2`, còn Thailand (pipeline giai đoạn đầu) dùng `NO2, CO, AAI, SO2`. Notebook training/evaluation đọc metadata hoặc config riêng cho từng dataset thay vì giả định một thứ tự S5P chung.

Korea dùng `pm10_unused` placeholder, còn một số tên từ Thailand (pipeline giai đoạn đầu) ghi là `pm10` do format ban đầu. Trong báo cáo và code hiện tại, slot này được hiểu là placeholder nếu không có PM10 thật.

Các index discrete được kiểm tra để tránh double-offset. Với Korea, `hour` nằm trong `0..23`, `weekday` trong `0..6`, và `wind_dir` trong `0..24`. Đây là điều kiện cần để embedding rời rạc hoạt động đúng, tránh việc nhiều giá trị bị clamp vào cùng bucket.

### Monthly round-robin split

Dữ liệu PM2.5 có tính mùa vụ rõ rệt. Nếu chia train/validation/test tuần tự theo thời gian, một split có thể chứa mùa ô nhiễm khác biệt so với split còn lại, làm đánh giá bị lệch. Đồ án dùng monthly round-robin split: các tháng được phân bổ luân phiên vào ba split để mỗi split có đại diện từ nhiều thời đoạn trong năm.

Cụ thể, đồ án dùng cycle 6 tháng lặp lại với pattern `(train, train, val, train, train, test)`, kèm `tail = (val, test)` cho phần dư khi tổng số tháng không chia hết cho 6. Với năm 2025 (12 tháng) của dataset Korea, hai cycle hoàn chỉnh phân bổ như sau:

- `train` = {1, 2, 4, 5, 7, 8, 10, 11} — 8 tháng
- `val`  = {3, 9} — 2 tháng
- `test` = {6, 12} — 2 tháng

Tỉ lệ là 67% train, 17% val và 17% test, gần với 60/20/20 nhưng phân bổ phủ đều bốn mùa thay vì gom theo thời đoạn liên tục. Mục tiêu của split không phải mô phỏng forecasting tương lai; nó phù hợp với mục tiêu chính là so sánh mô hình trong bài toán khôi phục trạm bị mask.

Trong đồ án, Spatial IDW xuất hiện ở hai vai trò khác nhau: baseline trong bảng so sánh (Chương 3.3.1) và anchor trong Residual formulation (2.5). Chương 3 báo cáo rõ metric theo từng protocol để tránh trộn lẫn hai vai trò này.

### Cấu hình huấn luyện

Cấu hình chính kế thừa từ mã nguồn STFNN gốc [10] với điều chỉnh cho dữ liệu Korea. Các siêu tham số chính của hai checkpoint (STFNN baseline và Residual + Quantize-Embed) được trình bày ở Bảng 2.3.

**Bảng 2.3.** Cấu hình siêu tham số huấn luyện của checkpoint chính trên Korea.

| Tham số | Ý nghĩa | STFNN baseline | Residual + QE |
|---|---|---:|---:|
| `window` | Số offset lịch sử trong sample | 6 | 6 |
| `skip_step` | Khoảng cách lát thời gian | 4 | 4 |
| `k_top` | Số neighbor gần nhất | 6 | 6 |
| `mask_ratio` | Tỉ lệ trạm bị che mỗi sample | 0.5 | 0.5 |
| `max_step` ($m$) | Số bước rời rạc Ring Estimation | 4 | 4 |
| `batch_size` | Sample mỗi batch | 16 | 8 |
| `epochs` | Số epoch huấn luyện | 10 | 15 |
| `lr` | Learning rate ban đầu | 1e-3 | 1e-3 |
| `lr_min` | Learning rate sàn (cosine) | 1e-5 | 1e-5 |
| `hid_dim` | Hidden dim MLP/Transformer | 64 | 64 |
| `nhead` | Số attention head | 1 | 1 |

`k_top=6` được giữ theo cấu hình triển khai STFNN gốc và notebook chính của đồ án. Bài báo STFNN [10] đánh giá nhiều mức mask ratio (25%, 50%, 75%); đồ án chọn `mask_ratio = 0.5` để thống nhất benchmark giữa các thí nghiệm và tăng độ khó khôi phục. Tham số `max_step = 4` (số bước rời rạc của RingEstimation) được chọn thấp hơn mức $m = 16$ của bài báo gốc do hạn chế VRAM trên phần cứng huấn luyện cục bộ (xem 3.1); giảm số bước rời rạc cho phép giữ batch size hợp lý mà không tràn bộ nhớ. Batch size của Residual+QE giảm còn 8 vì chi phí bộ nhớ của Quantize-Embed cao hơn baseline. Quá trình huấn luyện sử dụng Adam optimizer [23] và mixed precision [24] khi chạy trên CUDA, với scheduler Cosine annealing từ `lr` về `lr_min`.

Hàm mục tiêu huấn luyện là tổ hợp tuyến tính của MSE trên các trạm bị mask và MSE trên các trạm không bị mask trong sample, với trọng số chính ưu tiên phần mask:

$$
\mathcal{L} = w_m \cdot \mathcal{L}_{\text{mask}} + (1 - w_m) \cdot \mathcal{L}_{\text{non-mask}}, \tag{2.2}
$$

trong đó $w_m = \max(\text{mask\_ratio}, 1 - \text{mask\_ratio})$, $\mathcal{L}_{\text{mask}}$ và $\mathcal{L}_{\text{non-mask}}$ lần lượt là MSE trên hai phần (công thức 1.11 áp dụng riêng cho mỗi phần). Với `mask_ratio = 0.5`, $w_m = 0.5$ và hai phần đóng góp cân bằng. Validation và test chỉ tính MAE/RMSE trên phần mask. Curl được tính cho mỗi batch và ghi log để theo dõi tính gradient-like của trường vector học được (1.3.4.2), nhưng không được cộng vào hàm mục tiêu trong cấu hình hiện tại — đồ án theo bài báo gốc [10]: curl đóng vai trò interpretability metric, không phải hạng tử được tối ưu.

## Tích hợp Sentinel-5P

### S5P point-feature và broadcast theo ngày

Cách tích hợp S5P cơ bản là lấy giá trị vệ tinh tại tọa độ từng trạm, sau đó đưa vào tensor như đặc trưng của trạm đó. Phương án này tương thích trực tiếp với cấu trúc đầu vào của STFNN, nơi mỗi node/trạm có một vector đặc trưng. S5P không được xử lý như ảnh hoặc trường raster đầy đủ. Mỗi trạm chỉ nhận bốn giá trị tương ứng với CO, NO2, AAI và SO2. Thiết kế giúp tích hợp nhanh vào mã nguồn STFNN nhưng bỏ qua cấu trúc không gian liên tục của trường vệ tinh.

Dữ liệu PM2.5 và khí tượng được tổ chức theo giờ, trong khi S5P trong pipeline hiện tại là daily. Để đồng bộ, giá trị S5P của một ngày được broadcast cho toàn bộ 24 giờ trong ngày đó. Cách này xem S5P như nền khí quyển của ngày.

Giả định này hợp lý ở bước đầu vì nhiều sản phẩm vệ tinh không nhằm mô tả dao động theo từng giờ. Nó cũng giới hạn khả năng giải thích biến động PM2.5 theo giờ. Khi S5P không cải thiện rõ ràng (Chương 3.4), một nguyên nhân có thể là độ phân giải thời gian của S5P chưa đủ gần với mục tiêu hourly.

### Quantize-Embed S5P và hạn chế

Ngoài cách đưa S5P như đặc trưng liên tục, đồ án triển khai Quantize-Embed S5P. Ý tưởng là rời rạc hóa từng channel S5P thành các bucket theo quantile của train split, sau đó đưa bucket ID qua một lớp `nn.Embedding`. Cấu hình cụ thể được tóm tắt ở Bảng 2.4.

**Bảng 2.4.** Cấu hình Quantize-Embed S5P trong checkpoint Residual + QE.

| Tham số | Giá trị | Ý nghĩa |
|---|---:|---|
| `s5p_quantize_bins` | 20 | Số bucket quantile cho mỗi channel S5P |
| `s5p_vocab` | 21 | Tổng vocabulary embedding (20 bucket + 1 missing) |
| `s5p_embed_dim` | 8 | Số chiều embedding cho mỗi bucket |
| `missing_bucket_id` | 20 | Bucket dành riêng cho retrieval thiếu |

Cụ thể, với mỗi channel S5P, đồ án tính 19 ngưỡng quantile trên các giá trị hợp lệ của train split, tạo ra 20 bucket đều xác suất. Mỗi giá trị mới được phân vào một trong 20 bucket; giá trị thiếu được gán bucket ID 20 (dành riêng). Bốn channel S5P có bốn bộ ngưỡng quantile riêng vì thang đo tuyệt đối khác nhau giữa CO, NO2, AAI, SO2.

Về kiến trúc, bốn channel S5P sử dụng **bốn `nn.Embedding(21, 8)` riêng biệt** — tổng cộng $4 \times 21 \times 8 = 672$ tham số embedding. Bốn vector 8-chiều đầu ra được nối thành vector 32-chiều, sau đó đưa vào MLP cùng với các đặc trưng liên tục (khí tượng) và rời rạc (hour, weekday, wind_dir) khác.

Cách tiếp cận này có ba lợi ích. Thứ nhất, nó giảm nhạy với thang đo tuyệt đối khác nhau giữa các sản phẩm S5P. Thứ hai, nó cho phép mô hình học biểu diễn riêng cho missing thay vì nhầm missing với giá trị 0. Thứ ba, nó tránh giả định quan hệ tuyến tính giữa S5P và PM2.5.

Quantize-Embed không đảm bảo S5P có ích. Khi tín hiệu giữa S5P point-feature và PM2.5 mặt đất yếu, hoặc mô hình ưu tiên neighbor PM2.5 hơn nhánh đặc trưng, embedding S5P vẫn bị bỏ qua. Kết quả Chương 3 xác nhận hiện tượng này trong các checkpoint hiện tại.

Tổng hợp lại, cách tích hợp S5P hiện tại có các hạn chế chính sau:

- Đặc trưng dạng điểm tại trạm không khai thác trường vệ tinh đầy đủ.
- Daily broadcast làm mất biến động trong ngày.
- Column density không tương đương trực tiếp với PM2.5 mặt đất (xem 1.4.4).
- Tỉ lệ missing của một số sản phẩm cao.
- Nhánh đặc trưng của STFNN có thể yếu, khiến S5P không được sử dụng dù có tín hiệu — rủi ro mode collapse đã thảo luận ở 1.3.2.2.

Đồ án không khẳng định S5P sẽ cải thiện mô hình. Mục tiêu là đánh giá nghiêm túc cách tích hợp S5P đơn giản này và phân tích nguyên nhân nếu nó không hiệu quả.

## Biến thể Residual STFNN

### Động cơ và Spatial IDW anchor

Trong các thí nghiệm ban đầu, STFNN dựa mạnh vào neighbor PM2.5 và learned attention, trong khi nhánh đặc trưng đóng góp yếu. Khi mô hình học toàn bộ giá trị PM2.5 từ đầu, nó chọn chiến lược dễ nhất: học một dạng trung bình có trọng số của nhãn neighbor. Hiện tượng tương ứng với mode collapse được dự đoán lý thuyết ở 1.3.2.2 và được kiểm chứng thực nghiệm bằng probe model (2.7) trong Chương 3.5.

Residual STFNN được đề xuất để giảm vấn đề. Thay vì học toàn bộ PM2.5, mô hình bắt đầu từ một baseline không gian mạnh là Spatial IDW (xem 1.1.1), sau đó học phần correction còn lại. Kiến trúc tổng thể được minh họa trong Hình 2.2.

![Hình 2.2. Kiến trúc Residual STFNN: Spatial IDW anchor cung cấp dự đoán ban đầu, neural network học phần correction.](../figures/residual_stfnn_concept.png)

Spatial IDW anchor tính từ neighbor PM2.5 tại thời điểm hiện tại theo công thức Shepard [3]:

$$
\text{idw\_anchor}(q) = \sum_{i \in \mathcal{N}(q)} w_i \, y_i, \tag{2.3}
$$

trong đó $w_i$ là trọng số nghịch đảo khoảng cách đã chuẩn hóa (công thức 1.2), $y_i$ là PM2.5 quan sát tại neighbor $i$, và $\mathcal{N}(q)$ là tập neighbor của query $q$.

Residual anchor dùng **current-hour Spatial IDW** với `k_top = 6` và inverse Euclidean distance trên tọa độ chuẩn hóa, cùng ý tưởng neighbor weighting với Spatial IDW baseline (2.6). Điểm khác biệt quan trọng là anchor trong residual model được tính trong không gian PM2.5 đã station-normalize, sau đó denormalize bằng mean/std của target station. Vì vậy, metric R0 trong feature-mask evaluation không đồng nhất với canonical raw Spatial IDW ở bảng benchmark chính. Chương 3 báo cáo rõ hai protocol này để tránh trộn lẫn vai trò baseline và vai trò anchor.

Anchor cung cấp một dự đoán ban đầu hợp lý và không cần huấn luyện. Khi correction học được tiệm cận 0, residual model gần như tái tạo IDW anchor — đặt sàn dưới cho hiệu năng của Residual STFNN trong cùng protocol.

### Công thức residual target và hạn chế

Residual STFNN dự đoán theo dạng:

$$
\hat{y}_q = \text{idw\_anchor}(q) + \text{correction}_\theta(\mathbf{x}_q), \tag{2.4}
$$

trong đó $\text{idw\_anchor}(q)$ tính theo (2.3), $\text{correction}_\theta(\cdot)$ là phần hiệu chỉnh do neural network với tham số $\theta$ sinh ra, và $\mathbf{x}_q$ là vector đầu vào gồm embedding không-thời gian, đặc trưng khí tượng, S5P và thông tin neighbor. Mục tiêu huấn luyện tương đương học phần sai lệch:

$$
r_q = y_q - \text{idw\_anchor}(q). \tag{2.5}
$$

Trong triển khai, mô hình vẫn xuất ra dự đoán PM2.5 cuối $\hat{y}_q$, nhưng kiến trúc được tổ chức để Spatial IDW đóng vai trò điểm tựa và phần neural network học correction.

PM2.5 trong huấn luyện và suy luận được z-normalize theo thống kê của train split (xem 2.2). Mô hình dự đoán trong không gian đã chuẩn hóa; MAE và RMSE được tính sau khi đảo chuẩn hóa về đơn vị PM2.5 thật. Vì PM2.5 thực tế là đại lượng không âm nhưng correction có thể âm, giá trị sau đảo chuẩn hóa $\hat{y}_q$ có thể nhỏ hơn 0 trong các trường hợp PM2.5 thật rất thấp. Đồ án không kẹp dự đoán về 0 trước khi tính metric, để giữ tính nhất quán giữa Residual STFNN trong huấn luyện và đánh giá. Đây là trường hợp biên và là hạn chế đã được ghi nhận.

Về mặt thiết kế, kỳ vọng của residual formulation là làm bài toán học dễ hơn và buộc nhánh đặc trưng có cơ hội đóng góp vào phần sai lệch so với IDW. Khi IDW đã giải thích phần lớn tín hiệu không gian, các đặc trưng như khí tượng, thời gian hoặc S5P chỉ cần giúp sửa những trường hợp IDW sai.

Residual formulation cũng có hạn chế. Khi IDW anchor yếu (ví dụ vùng trạm rất thưa), phần correction phải bù khoảng cách lớn, làm gánh nặng học chuyển hoàn toàn sang neural network. Mô hình cũng có thể bị bias về dạng "luôn gần IDW", giảm khả năng học các pattern khác biệt rõ với nội suy khoảng cách. Vì residual model gắn chặt với protocol Spatial IDW (k_top, neighbor selection), thay đổi protocol IDW kéo theo thay đổi cả baseline lẫn correction model — cần kiểm soát chặt khi so sánh.

Chương 3 kiểm chứng hai câu hỏi riêng biệt: residual formulation có cải thiện so với STFNN baseline hay không, và phần cải thiện đó có đến từ S5P hay không. Cách tách hai câu hỏi giúp tránh gán nhầm gain của residual target cho dữ liệu vệ tinh.

## Hệ baseline so sánh

### Baseline tham chiếu (Global mean, Station mean, Persistence)

Ba baseline tham chiếu cung cấp các mức lỗi tối thiểu để so sánh các phương pháp phức tạp hơn.

**Global mean**

Dự đoán mọi query bằng trung bình PM2.5 trên train split. Đây là dự đoán đơn giản nhất, không khai thác bất kỳ cấu trúc nào.

**Station mean**

Dự đoán bằng trung bình lịch sử của trạm tính trên train split; trạm chưa có lịch sử train (hiếm gặp do lọc theo coverage) dùng giá trị dự phòng là global train mean. Baseline này cho biết mức lỗi khi khai thác station-level statistics nhưng không khai thác cấu trúc không gian tức thời.

Nếu Global mean và Station mean kém xa Spatial IDW và STFNN ở Chương 3, kết quả xác nhận cấu trúc không gian tại từng timestamp là thông tin quan trọng.

**Persistence**

Dự đoán PM2.5 hiện tại bằng giá trị PM2.5 quá khứ gần nhất của cùng trạm. Đây là tham chiếu autoregressive riêng, sử dụng giả định khác hẳn các phương pháp không gian: Persistence cần lịch sử PM2.5 của chính target station, trong khi STFNN và các baseline không gian loại target khỏi neighbor set hoàn toàn (2.1). Vì protocol khác nhau, Persistence không apples-to-apples với bài toán suy luận tại vị trí mới hoặc trạm chưa quan sát.

Persistence là baseline mạnh khi PM2.5 thay đổi chậm theo thời gian. Trong báo cáo, nó được giữ ở vai trò tham chiếu autoregressive — cho biết tín hiệu thời gian mạnh đến mức nào — nhưng không dùng làm baseline chính để kết luận về suy luận không gian.

### Baseline không gian (Spatial IDW, ST-IDW)

Spatial IDW (xem 1.1.1) là baseline chính cho suy luận không gian. Nó dùng PM2.5 của các trạm lân cận tại cùng timestamp và trọng số nghịch đảo khoảng cách. ST-IDW (1.1.2) mở rộng bằng cách dùng thêm các lát thời gian lịch sử theo `window` và `skip_step`.

Hai baseline này trực tiếp liên quan đến STFNN vì STFNN cũng dựa trên neighbor set không-thời gian. Khi STFNN vượt IDW, mô hình có thể đã khai thác thêm thông tin ngoài heuristic khoảng cách — ví dụ learned attention hoặc correction path. Khi STFNN không vượt IDW, cần xem xét khả năng mode collapse về nội suy đơn giản (1.3.2.2).

### Baseline học máy và học sâu (KNN, Random Forest, GraphMAE-style)

**KNN và Random Forest**

KNN và Random Forest (1.1.3) được triển khai để so sánh với các phương pháp học máy truyền thống. KNN dùng trung bình của các neighbor gần nhất. Random Forest học ánh xạ từ đặc trưng thủ công (neighbor PM2.5, khoảng cách, tọa độ, biến phụ trợ) sang PM2.5 target. Hai baseline này kiểm tra STFNN có thật sự cần kiến trúc neural field/attention hay chỉ cần một mô hình ML truyền thống đơn giản.

**GraphMAE-style**

Baseline này được đưa vào vì bài toán có cùng tinh thần masked node reconstruction (1.2.3). Mô hình mask một phần node và học khôi phục giá trị từ biểu diễn graph/neighborhood. Trong đồ án, đây là phiên bản tự triển khai gọn, không phải bản tái triển khai chính thức của GraphMAE [9]. Vai trò của nó là tạo một đối chứng deep graph đơn giản. Khi STFNN vượt GraphMAE-style, kết quả ủng hộ việc dùng kiến trúc chuyên biệt cho trường không-thời gian thay vì masked autoencoder chung.

## Khung chẩn đoán mô hình

### Feature masking và component ablation

Khung chẩn đoán mô hình gồm hai loại can thiệp bổ sung lẫn nhau: feature masking can thiệp đầu vào ở thời điểm suy luận, còn component ablation can thiệp trực tiếp vào kiến trúc.

**Feature masking**

Kỹ thuật này kiểm tra độ nhạy của checkpoint bằng cách tắt từng nhóm feature tại thời điểm suy luận. Các nhóm chính gồm S5P, meteo, discrete/time và placeholder PM10. Khi bỏ một nhóm feature mà MAE gần như không đổi, có thể suy luận checkpoint không phụ thuộc mạnh vào nhóm đó. Feature masking không tương đương ablation huấn luyện lại từ đầu. Nó cho biết checkpoint đã huấn luyện đang dùng feature nào, nhưng không chứng minh nếu huấn luyện lại từ đầu với feature đó thì kết quả sẽ ra sao.

**Component ablation**

Khác với feature masking, can thiệp này tác động vào các phần của mô hình như nhánh đặc trưng và nhánh attention. Ví dụ, có thể tắt phần feature-estimation, thay learned attention bằng uniform attention hoặc IDW-style attention, hoặc so sánh chế độ dynamic graph với trọng số dựa trên khoảng cách. Mục tiêu là xác định thành phần nào trong kiến trúc thật sự tạo ra cải thiện.

### Attention visualization và probe model

Ngoài can thiệp ở 2.7.1, hai kỹ thuật quan sát sau cung cấp diễn giải sâu hơn về hành vi của checkpoint đã huấn luyện.

**Attention visualization**

Kỹ thuật này giúp quan sát mô hình đang chọn neighbor nào, trọng số có tập trung vào neighbor gần nhất hay không, và có khác IDW không. Đây là phân tích hỗ trợ để giải thích vì sao STFNN vượt hoặc không vượt Spatial IDW trên từng dataset. Các hình attention không thay thế metric định lượng, nhưng giúp báo cáo dễ bảo vệ hơn vì mô hình không còn là hộp đen hoàn toàn.

**Probe model**

Đây là kỹ thuật chẩn đoán đa góc dùng để kiểm tra mode collapse trên checkpoint đã train. Đồ án sử dụng các phép đo chính sau:

- **Tỉ lệ magnitude $|\text{est\_labels}| / |\text{ngb\_label}|$**: so sánh độ lớn của correction từ feature path với neighbor label baseline. Tỉ lệ nhỏ (≪ 1) cho thấy feature path đóng góp yếu so với neighbor.
- **Tương quan Pearson $r$ giữa đầu ra feature-estimation và PM2.5 target**: định nghĩa $r = \text{cov}(\text{est\_labels}, y) / (\sigma_{\text{est}} \sigma_y)$. $r \approx 0$ cho thấy feature path không học tín hiệu có ý nghĩa cho target.
- **Δ MAE khi zero-out các nhóm feature**: tắt từng nhóm feature ở suy luận (thực chất là phép đo feature masking áp dụng làm probe), đo thay đổi MAE. Δ MAE nhỏ cho thấy checkpoint không phụ thuộc nhóm feature đó.
- **Attention entropy và số neighbor hiệu dụng**: phân tích phân phối trọng số attention. Entropy cao + nhiều neighbor active cho thấy attention học mạnh; entropy thấp với trọng số tập trung 1–2 neighbor gần nhất cho thấy attention gần IDW.
- **MAE so với Spatial IDW**: so sánh trực tiếp checkpoint với baseline IDW. MAE ≈ IDW là dấu hiệu mạnh của mode collapse.

Khi nhiều phép đo cùng chỉ ra collapse (tỉ lệ |est|/|ngb| nhỏ, r ≈ 0, Δ MAE ≈ 0, attention entropy thấp, MAE ≈ IDW), kết luận có độ tin cậy cao hơn so với chỉ một phép đo. Kết quả probe cụ thể được trình bày ở Chương 3.5.

### Phân tích đóng góp của S5P

Đóng góp của S5P được đánh giá theo hai trục:

**(a) Phương pháp đo**:

- *Tại thời điểm huấn luyện*: so sánh checkpoint Residual STFNN huấn luyện với và không có S5P (xem 2.5). Cách triển khai cụ thể của "không có S5P": cờ `use_s5p = False` trong config. Khi cờ tắt, các giá trị thô S5P ở slot [2, 3, 4, 5] được set thành NaN trước khi huấn luyện, do đó tất cả đi vào missing bucket (bucket ID 20) qua Quantize-Embed. Slot không bị xóa và số tham số mô hình giữ nguyên — ablation là apples-to-apples về kiến trúc, chỉ khác ở nội dung S5P đầu vào.
- *Tại thời điểm suy luận*: feature masking trên checkpoint đã huấn luyện — tắt S5P ở suy luận, đo Δ MAE. Bổ sung là S5P-only (tắt mọi feature ngoài S5P) để xem checkpoint có học tín hiệu từ S5P hay không.

**(b) Dataset**:

- *Korea*: dataset chính của đồ án.
- *Thailand*: dataset đối chiếu để kiểm tra kết luận có lặp lại ở vùng địa lý khác hay không.

Cách kết hợp nhiều phân tích giúp tránh kết luận vội từ một run đơn lẻ. Khi tất cả cho thấy S5P không tạo cải thiện đáng kể, kết luận không cải thiện đáng tin hơn.

## Giao thức đánh giá

### Split và tham số đánh giá

Dữ liệu chia theo monthly round-robin (2.3) để giảm lệch mùa vụ giữa train, validation và test. Split theo tháng phù hợp với mục tiêu suy luận không gian vì mỗi split có đại diện từ nhiều giai đoạn trong năm thay vì chỉ một đoạn thời gian liên tục. Train split dùng để fit normalizer và huấn luyện mô hình. Validation dùng để chọn checkpoint/best epoch. Test dùng để báo cáo kết quả cuối.

Bên cạnh cách chia split, giao thức còn được xác định bởi bốn tham số chính được tóm tắt ở Bảng 2.5.

**Bảng 2.5.** Các tham số chính của giao thức đánh giá.

| Tham số | Vai trò | Giá trị |
|---|---|---:|
| `mask_ratio` | Tỉ lệ trạm hợp lệ bị che mỗi sample | 0.5 |
| `k_top` | Số neighbor gần nhất dùng cho mỗi target | 6 |
| `window` | Số offset lịch sử; sample có `window + 1` lát gồm current và history | 6 |
| `skip_step` | Khoảng cách giữa các lát thời gian | 4 |

`mask_ratio = 0.5` và `k_top = 6` được giữ cho tất cả thí nghiệm chính. Với `window = 6` và `skip_step = 4`, mỗi sample chứa 7 lát thời gian, nhìn lại tối đa $6 \times 4 = 24$ giờ. `window` và `skip_step` ảnh hưởng đến độ dài lịch sử nhìn lại: `skip_step` lớn cho phép sample nhìn xa hơn nhưng giảm độ phân giải thời gian; `skip_step` nhỏ giữ lịch sử dày hơn nhưng tăng chi phí tính toán.

### Metric và nguyên tắc so sánh

Metric chính là MAE (công thức 1.12) vì dễ diễn giải và ổn định hơn với outlier. RMSE (1.13) báo cáo kèm để phản ánh lỗi lớn. MAPE được giữ nếu có nhưng không dùng để xếp hạng chính vì PM2.5 có thể rất thấp hoặc bằng 0.

Tương quan Pearson $r$ được sử dụng trong probe model (2.7) để đo mức độ học của nhánh đặc trưng đối với target; không phải metric chính cho xếp hạng mô hình.

Trong bản hiện tại của đồ án, các kết quả chính vẫn là run/checkpoint đơn lẻ. Đồ án đã bổ sung per-query prediction/error cache và paired bootstrap theo station cho các so sánh neural chính trên Korea, đồng thời dùng cluster bootstrap cho audit Spatial IDW. Tuy nhiên, đồ án chưa có multi-seed và chưa có paired bootstrap đầy đủ cho Thailand. Vì vậy các delta MAE rất nhỏ, đặc biệt khi so sánh có/không có S5P, vẫn được diễn giải thận trọng: nếu khoảng tin cậy chứa 0 thì không xem là cải thiện có bằng chứng thống kê.

Bên cạnh việc chọn metric và kiểm định bất định, kết luận đáng tin còn yêu cầu nguyên tắc so sánh công bằng giữa các mô hình. Cụ thể, các mô hình so sánh phải dùng cùng split, cùng mask ratio, cùng query set và cùng metric. Các baseline không dùng cùng giả định phải được ghi rõ vai trò. Ví dụ, Persistence dùng lịch sử của chính target station nên chỉ là tham chiếu autoregressive, không phải baseline chính cho suy luận không gian tổng quát.

Các thử nghiệm sanity check (smoke run) chỉ dùng để kiểm tra mã nguồn, không đưa vào bảng kết quả. Các thí nghiệm thăm dò chỉ đưa vào phụ lục nếu không có kết quả chính thức đủ mạnh.

## Kết luận chương

Chương này đã mô tả phương pháp triển khai của đồ án: phát biểu bài toán masked-station spatial PM2.5 inference, xây dựng dữ liệu PM2.5–khí tượng–Sentinel-5P thành tensor không-thời gian, điều chỉnh STFNN cho schema mới, tích hợp S5P theo cách point-feature daily-broadcast và Quantize-Embed, đề xuất Residual STFNN với Spatial IDW anchor, xây dựng hệ baseline đầy đủ và thiết kế khung chẩn đoán đa góc gồm cả probe model. Các quyết định thiết kế phục vụ mục tiêu kiểm chứng hai câu hỏi chính: STFNN có cải thiện so với baseline truyền thống hay không, và Sentinel-5P có đóng góp đáng kể vào suy luận PM2.5 mặt đất hay không.

Chương 3 trình bày kết quả thực nghiệm trên Korea và Thailand, đồng thời phân tích liệu STFNN và Sentinel-5P có mang lại cải thiện thực sự trong bài toán suy luận PM2.5 theo không gian hay không.
