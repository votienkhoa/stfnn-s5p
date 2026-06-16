# Audit Notes Cho Báo Cáo

Cập nhật: 2026-06-09.

## Kết Quả Được Dùng Chính Thức

- Korea benchmark chính: `reports/tables/final_korea_benchmark.csv`.
- Korea STFNN variants: `reports/tables/final_korea_benchmark.csv` and locked per-query cache in `reports/tables/korea_prediction_cache_manifest.csv`.
- Korea S5P contribution: `reports/tables/s5p_contribution_summary.csv` and `reports/tables/korea_neural_paired_bootstrap_ci.csv`.
- Korea feature-mask diagnostic: `reports/tables/korea_residual_feature_mask_eval.csv`.
- Korea IDW protocol audit: `reports/tables/spatial_idw_protocol_audit.csv`.
- Korea component ablation diagnostic: `reports/tables/korea_component_ablation.csv`.
- Thailand component ablation diagnostic: `reports/tables/thailand_component_ablation.csv`.
- Thailand cross-dataset summary: `reports/tables/final_thailand_summary.csv` and `reports/tables/thailand_baseline_test_completion.csv`.
- Korea attention diagnostic: `reports/tables/korea_attention_diagnostics.csv` and `reports/figures/korea_attention_query_vs_idw_examples.png`.

## Kết Quả Không Dùng Trong Báo Cáo Chính

- Mọi file `*_smoke.csv`.
- Checkpoint smoke trong `STFNN/logs/korea/residual_feature_ablation_smoke/`.
- S5P gradient prior và QA-mask nếu không có bảng kết quả chính thức mới.

## Điểm Đã Kiểm Tra

1. `[RESOLVED]` Spatial IDW trong `korea_baselines_comparison.csv` khác R0 Spatial IDW trong `korea_residual_feature_mask_eval.csv`:
   - Baseline table: val MAE 3.9145, test MAE 4.1598.
   - Feature-mask R0: val MAE 3.5086, test MAE 3.7936.
   - Audit P0 (`reports/tables/spatial_idw_protocol_audit.csv`) xác nhận hai protocol dùng cùng số query (`val_n = 406178`, `test_n = 412074`) nhưng khác không gian tính toán.
   - Canonical benchmark tính IDW trực tiếp trên PM2.5 raw; residual R0 tính IDW trên label đã station-normalize rồi denormalize theo target-station statistics.
   - Kết luận: không trộn R0 với canonical raw Spatial IDW. R0 chỉ là residual anchor reference.

## Điểm Cần Kiểm Tra Tiếp

1. Korea data có một số station coverage thấp:
   - Median station coverage khoảng 95.63%.
   - 1 station coverage bằng 0; 2 station coverage <= 50%; 26 station coverage <= 80%.
   - Báo cáo cần ghi đây là caveat data quality.

2. Outlier PM2.5:
   - Korea max PM2.5 = 985, nhưng p99.9 = 94; điểm >=500 chiếm khoảng 0.0007%.
   - Thailand max PM2.5 = 1690, p99.9 = 349; điểm >=500 chiếm khoảng 0.0243%.
   - RMSE cần diễn giải kèm outlier.

3. Discrete features:
   - Korea `weather` và `holiday` hiện constant 0.
   - Khi nói discrete/time features có tác động, cần ghi rõ chủ yếu là hour, weekday và wind direction, không phải weather/holiday.

4. MAPE:
   - MAPE cao và không ổn định vì PM2.5 có giá trị rất nhỏ hoặc bằng 0.
   - Chỉ dùng MAE/RMSE làm metric chính.

5. Bootstrap/paired CI cho neural checkpoints:
   - Audit IDW đã có cluster bootstrap theo timestamp trong `reports/tables/bootstrap_ci_summary.csv`.
   - Korea đã có per-query prediction/error cache cho STFNN baseline, Residual no-S5P, Residual with-S5P và Spatial IDW canonical.
   - Paired bootstrap theo station cho Korea đã được ghi ở `reports/tables/korea_neural_paired_bootstrap_ci.csv`.
   - Thailand và các biến thể train-from-scratch ablation vẫn chưa có per-query cache/CI đầy đủ.

## Điểm Đã Hoàn Thành

1. Hình minh họa STFNN/masked-station:
   - Đã tạo `reports/figures/stfnn_architecture_concept.png` và `reports/figures/masked_station_reconstruction_concept.png`.
   - Đã chèn vào Chương 2 theo cấu trúc báo cáo hiện tại: Hình 2.1 và Hình 2.2.

2. P1 per-query prediction/error cache:
   - Đã tạo `reports/analysis/p1_neural_per_query_cache_korea.ipynb`.
   - Đã lưu cache ở `reports/predictions/korea_*_per_query.csv.gz`.
   - Đã tạo `reports/tables/korea_prediction_cache_manifest.csv`, `reports/tables/korea_neural_paired_bootstrap_ci.csv`, và `reports/tables/korea_error_stratified_summary.csv`.

3. P2 Thailand baseline/test completion:
   - Đã tạo `reports/analysis/p2_thailand_baseline_test_completion.ipynb`.
   - Đã tạo `reports/tables/thailand_baseline_test_completion.csv`.
   - Đã cập nhật `reports/tables/final_thailand_summary.csv`.

4. P3 attention visualization:
   - Đã export hình attention thật từ `STFNN/korea/attention_viz_korea.ipynb`.
   - Hình chính: `reports/figures/korea_attention_query_vs_idw_examples.png`.
   - Bảng tóm tắt: `reports/tables/korea_attention_diagnostics.csv`.

## Kết Luận An Toàn Hiện Tại

- Residual STFNN cải thiện nhẹ nhưng có CI paired rõ ràng trên Korea; Thailand residual evidence hiện mixed giữa validation và test.
- S5P daily point-feature không tạo cải thiện đáng kể trên Korea và Thailand; Korea paired CI chứa 0 cho with-vs-without S5P.
- Feature path của STFNN yếu/mode-collapsed trong các checkpoint đã probe.
- Attention/residual formulation là phần có giá trị hơn so với cách ghép S5P hiện tại.
