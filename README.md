# STFNN + Sentinel-5P for PM2.5 inference

Thesis project: re-implement Spatio-Temporal Field Neural Network (STFNN, Feng et al. IJCAI 2024) for masked-station PM2.5 inference, augmented with Sentinel-5P TROPOMI satellite features. Cross-dataset evaluation on Korea (612 stations) and Thailand (245 stations).

## Structure

- `pipeline/` — 4-notebook data pipeline (OpenAQ + Open-Meteo + GEE Sentinel-5P → tensor)
- `STFNN/` — model implementation
  - `korea/`, `thailand/` — per-dataset experiments
  - `shared/` — common code
  - `logs/` — training logs + checkpoints
- `legacy/stfnn_original_source/` — original Yutong Feng STFNN code for reference
- `reports/` — experiment registry, tables, figures, thesis chapters
- `data/` — raw + processed data (gitignored, regenerable via pipeline)

## Reproducibility

Data is gitignored. To regenerate:
1. Set credentials for OpenAQ and Google Earth Engine
2. Run notebooks in `pipeline/01` → `pipeline/04` in order
3. Train via `STFNN/korea/` or `STFNN/thailand/` notebooks

## Key findings

See `RESULTS.md` and `reports/thesis/` for full results. Headline:
- STFNN beats Spatial IDW by 9.4% on Korea; matches IDW on Thailand
- Mode collapse confirmed cross-dataset: STFNN's feature path is unused; value comes from learned attention
- Sentinel-5P daily point-feature contributes ≈ 0 to PM2.5 inference (replicated on both datasets)

## License

Thesis code for educational use. Original STFNN source under its respective license (see `legacy/stfnn_original_source/`).
