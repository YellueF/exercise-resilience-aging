# Multi-System Regulatory Stability in Aging

Code for *Longitudinal Multi-System Regulatory Convergence as a Marker of Resilience in Human Aging*.

## Contents

| File | Analysis |
| --- | --- |
| `notebooks/01_data_preparation.ipynb` | Data preparation and clinical variables |
| `notebooks/02_feature_screening.ipynb` | Missingness, categorical and continuous feature screening |
| `notebooks/03_model_data_preparation.ipynb` | Model inputs and outcome encoding |
| `notebooks/04_regulatory_pattern_models.ipynb` | Regulatory pattern classification |
| `notebooks/05_mortality_models.ipynb` | Mortality classification |
| `notebooks/06_feature_group_ablation.ipynb` | Feature importance and domain ablation |
| `notebooks/07_longitudinal_pattern_transitions.ipynb` | Longitudinal pattern changes and movement associations |
| `scripts/constitution_by_age.py` | Pattern distributions across age groups |

## Environment

```bash
pip install -r requirements.txt
jupyter lab
```

Data paths are configured through `MSRS_DATA_DIR` or `MSRS_DATA_FILE`. Analysis outputs are saved under `results/`.

```bash
python scripts/constitution_by_age.py --input /path/to/data.xlsx --output results/age_distribution.xlsx
```
