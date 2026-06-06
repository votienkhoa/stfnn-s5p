# STFNN Workspace

This folder is organized by dataset and experiment role.

## Active Korea Workflow

Use `korea/` for the current thesis experiments on the Korea dataset:

- `stfnn.ipynb`: main STFNN training notebook.
- `baselines_comparison_korea.ipynb`: heuristic baselines plus the original STFNN baseline.
- `knn_baseline_korea.ipynb`: paper-aligned KNN statistical baseline.
- `rf_baseline_korea.ipynb`: paper-aligned Random Forest statistical baseline.
- `graphmae_baseline_korea.ipynb`: self-contained GraphMAE-style masked graph autoencoder baseline.
- `stfnn_variants_comparison_korea.ipynb`: trained STFNN variant comparison, including residual/QE and S5P on/off.
- `probe_model_korea.ipynb`: model internals and feature/attention diagnostics.
- `stfnn_ablation_korea.ipynb`: controlled ablation of feature path and attention.
- `stfnn_residual_target_korea.ipynb`: residual-target extension experiment.
- `residual_feature_ablation_korea.ipynb`: residual R1-R6 feature-group ablation for meteo, discrete, and S5P contribution.
- `residual_feature_mask_eval_korea.ipynb`: fast eval-time feature masking on an existing residual checkpoint.

Canonical Korea data lives at `../data/korea/stfnn/`.

## Thailand Experiments

Use `thailand/` for the earlier Thailand notebooks. These are kept for reference,
thesis discussion, and experiment history. Canonical Thailand data remains at
`../data/stfnn_th/`.

## Shared Notebooks

Use `shared/` for notebooks or helpers that are not tied to a single active
experiment, such as conversion or visualization utilities.

## Logs And Checkpoints

Logs are consolidated under `logs/`:

- `logs/korea/baseline/`
- `logs/korea/residual/`
- `logs/korea/residual_feature_ablation/`
- `logs/korea/residual_feature_ablation_smoke/`
- `logs/thailand/baseline/`
- `logs/thailand/qe/`
- `logs/thailand/residual/`

The original STFNN source files and archived runtime scripts are under
`../legacy/stfnn_original_source/`.
