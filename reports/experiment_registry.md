# Experiment Registry

This registry is the reporting source of truth for non-smoke experiments. Smoke runs are excluded from thesis tables.

| ID | Dataset | Role | Notebook / Source | Artifact | Config | Val MAE | Test MAE | Conclusion |
|---|---|---|---|---|---|---:|---:|---|
| KR-H01 | Korea | Main benchmark | `STFNN/korea/baselines_comparison_korea.ipynb` | `reports/tables/korea_baselines_comparison.csv` | masked-station inference, `mask_ratio=0.5`, `k=6` | 3.9145 spatial IDW | 4.1598 spatial IDW | Canonical baseline table for heuristic spatial baselines; Persistence is autoregressive reference, not the main spatial baseline. |
| KR-KNN01 | Korea | Classical baseline | `STFNN/korea/knn_baseline_korea.ipynb` | `reports/tables/korea_knn_baseline.csv` | best tested `k=6` | 3.9542 | 4.1924 | KNN is worse than STFNN and Spatial IDW under the current benchmark protocol. |
| KR-RF01 | Korea | Classical ML baseline | `STFNN/korea/rf_baseline_korea.ipynb` | `reports/tables/korea_rf_baseline.csv` | `n_estimators=160`, `max_depth=24`, `max_train_rows=200000` | 3.9575 | 4.1225 | RF is competitive with KNN/IDW but below STFNN variants. |
| KR-G01 | Korea | Deep graph baseline | `STFNN/korea/graphmae_baseline_korea.ipynb` | `reports/tables/korea_graphmae_baseline.csv` | GraphMAE-style, `epochs=30`, `graph_k=8`, `hidden_dim=64` | 4.0133 | 4.1770 | Self-contained GraphMAE-style baseline; not an official reproduction. |
| KR-B01 | Korea | Main STFNN baseline | `STFNN/korea/stfnn.ipynb` | `STFNN/logs/korea/baseline/2026-06-02_16-14-06/model_parameter.pth` | `window=6`, `skip_step=4`, `k_top=6`, `use_s5p=True` | 3.5469 | 3.8258 | Original STFNN objective adapted to Korea; learned attention improves over canonical spatial baselines but still loses to Persistence reference. |
| KR-R02 | Korea | Main residual STFNN + S5P | Kaggle run / `STFNN/korea/stfnn_residual_target_korea.ipynb` | `STFNN/logs/korea/residual/2026-06-03_11-26-56_with_s5p/model_parameter.pth` | residual target, quantize-embed S5P, `use_s5p=True` | 3.5037 | 3.7893 | Residual target improves over STFNN baseline; paired no-S5P run shows S5P is not the source of gain. |
| KR-R03 | Korea | Main residual STFNN without S5P | Kaggle run / `STFNN/korea/stfnn_residual_target_korea.ipynb` | `STFNN/logs/korea/residual/2026-06-03_14-48-51_without_s5p/model_parameter.pth` | residual target, quantize-embed path, `use_s5p=False` | 3.5030 | 3.7884 | Slightly better than with-S5P; selected as the strongest current STFNN variant. |
| KR-D01 | Korea | Diagnostic feature masking | `STFNN/korea/residual_feature_mask_eval_korea.ipynb` | `reports/tables/korea_residual_feature_mask_eval.csv` | eval-time masking on KR-R02 checkpoint | 3.5039 full no-pm10 | 3.7891 full no-pm10 | Sensitivity analysis: discrete/time features matter most; S5P and meteo effects are tiny. |
| KR-D02 | Korea | Diagnostic attention/probe | `STFNN/korea/probe_model_korea.ipynb`, `STFNN/korea/attention_viz_korea.ipynb` | notebook outputs | baseline checkpoint KR-B01 | - | - | Feature path is weak/mode-collapsed; attention path carries most useful behavior. |
| TH-H01 | Thailand | Cross-dataset summary | `RESULTS.md` / Thailand notebooks | `reports/tables/final_thailand_summary.csv` | secondary dataset, monthly round-robin | 7.9700 spatial IDW | - | Thailand is used as external validation, not the main leaderboard. |
| TH-B01 | Thailand | STFNN baseline | `STFNN/thailand/stfnn_ablation.ipynb` | `STFNN/logs/thailand/baseline/2026-05-21_21-46-13/model_parameter.pth` | `window=6`, `skip_step=4`, `k_top=6`, `cont_feat_dim=10` | 7.9625 | - | Thailand baseline approximately matches Spatial IDW; feature path contributes very weakly. |
| TH-R01 | Thailand | Residual STFNN + S5P | `STFNN/thailand/stratified_eval.ipynb` | `STFNN/logs/thailand/residual/2026-05-27_18-32-43/model_parameter.pth` | residual target with S5P | 7.8545 | 6.1900 | Residual target improves over baseline, but paired no-S5P comparison does not support S5P as the driver. |
| TH-R02 | Thailand | Residual STFNN without S5P | `STFNN/thailand/stratified_eval.ipynb` | `STFNN/logs/thailand/residual/2026-05-27_23-26-55/model_parameter.pth` | residual target without S5P | 7.8529 | 6.2030 | No-S5P is slightly better on validation; S5P contribution remains effectively zero/noise. |
| TH-QE01 | Thailand | Exploratory | `STFNN/thailand/stfnn_quantize_embed.ipynb` | `STFNN/logs/thailand/qe/2026-05-27_01-45-47/model_parameter.pth` | quantize-embed S5P | - | 6.2239 | Kept for appendix/history, not a core claim. |

## Reporting Notes

- Use `reports/tables/final_korea_benchmark.csv` as the main Korea benchmark table.
- Use `reports/tables/final_thailand_summary.csv` only for cross-dataset discussion.
- Use `reports/tables/s5p_contribution_summary.csv` for the Sentinel-5P contribution claim.
- Do not use `*_smoke.csv` or smoke checkpoints in thesis results.
- [CHECK] Spatial IDW in `korea_baselines_comparison.csv` differs from R0 Spatial IDW in `korea_residual_feature_mask_eval.csv`; do not mix them as one identical number until the protocol difference is resolved.
