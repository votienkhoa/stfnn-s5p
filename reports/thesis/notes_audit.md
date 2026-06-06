# Audit Notes Cho Báo Cáo

Cập nhật: 2026-06-06.

## Kết Quả Được Dùng Chính Thức

- Korea benchmark chính: `reports/tables/final_korea_benchmark.csv`.
- Korea STFNN variants: `reports/tables/korea_stfnn_variants_comparison.csv`.
- Korea S5P contribution: `reports/tables/s5p_contribution_summary.csv`.
- Korea feature-mask diagnostic: `reports/tables/korea_residual_feature_mask_eval.csv`.
- Thailand cross-dataset summary: `reports/tables/final_thailand_summary.csv`.

## Kết Quả Không Dùng Trong Báo Cáo Chính

- Mọi file `*_smoke.csv`.
- Checkpoint smoke trong `STFNN/logs/korea/residual_feature_ablation_smoke/`.
- S5P gradient prior và QA-mask nếu không có bảng kết quả chính thức mới.

## Điểm Cần Kiểm Tra

1. `[CHECK]` Spatial IDW trong `korea_baselines_comparison.csv` khác R0 Spatial IDW trong `korea_residual_feature_mask_eval.csv`:
   - Baseline table: val MAE 3.9145, test MAE 4.1598.
   - Feature-mask R0: val MAE 3.5086, test MAE 3.7936.
   - Không nên dùng hai số này như cùng một baseline cho đến khi audit protocol xong.

2. Korea data có một số station coverage thấp:
   - Median station coverage khoảng 95.63%.
   - 1 station coverage bằng 0; 2 station coverage <= 50%; 26 station coverage <= 80%.
   - Báo cáo cần ghi đây là caveat data quality.

3. Outlier PM2.5:
   - Korea max PM2.5 = 985, nhưng p99.9 = 94; điểm >=500 chiếm khoảng 0.0007%.
   - Thailand max PM2.5 = 1690, p99.9 = 349; điểm >=500 chiếm khoảng 0.0243%.
   - RMSE cần diễn giải kèm outlier.

4. Discrete features:
   - Korea `weather` và `holiday` hiện constant 0.
   - Khi nói discrete/time features có tác động, cần ghi rõ chủ yếu là hour, weekday và wind direction, không phải weather/holiday.

5. MAPE:
   - MAPE cao và không ổn định vì PM2.5 có giá trị rất nhỏ hoặc bằng 0.
   - Chỉ dùng MAE/RMSE làm metric chính.

6. Hình minh họa Chương 1:
   - Cần tạo `Fig 1.1` minh họa kiến trúc STFNN ở mức khái niệm: query, neighbor set, FeatFusion, RingEstimation, STAttention/PyramidalInference và output.
   - Cần tạo `Fig 1.2` minh họa masked-station reconstruction: target bị che, neighbor quan sát được và dự đoán PM2.5 tại target.
   - Không nên dùng hình lấy trực tiếp từ paper nếu chưa xử lý quyền/citation; tốt hơn là tự vẽ lại sơ đồ khái niệm cho đồ án.

## Kết Luận An Toàn Hiện Tại

- Residual STFNN cải thiện nhẹ so với STFNN baseline.
- S5P daily point-feature không tạo cải thiện đáng kể trên Korea và Thailand.
- Feature path của STFNN yếu/mode-collapsed trong các checkpoint đã probe.
- Attention/residual formulation là phần có giá trị hơn so với cách ghép S5P hiện tại.
