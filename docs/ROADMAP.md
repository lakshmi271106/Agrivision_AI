# AgriVision AI roadmap

This roadmap records the current implementation. Modules may be used independently and require user-provided data where noted.

## Implemented application modules

- **Yield comparison:** uploaded CSV, column validation, leakage exclusions, preprocessing pipeline, reproducible random train/test split, mean baseline, Linear Regression, Random Forest, optional XGBoost, MAE/RMSE/R², and held-out predictions.
- **Data explorer:** schema, summary statistics, missingness, numeric charts, correlation matrix, exploratory K-Means, and monthly/quarterly/yearly aggregation when date data is present.
- **Leaf disease:** upload validation and ResNet18 inference interface; exporter and training/evaluation scripts are provided. Real inference requires external data, training, and optional dependencies.
- **Knowledge retrieval:** local TF-IDF retrieval over agricultural files supplied by the user, with file and PDF-page references; no paid API or ungrounded generation.
- **Documentation and tests:** Windows setup, dataset acquisition/license notes, evaluation guidance, and automated smoke/unit tests.

## Future research work

The UI uses random row splits for yield comparisons; add group/time-aware selectable evaluation and persistence only when an appropriate real dataset is selected. Field validation is required for disease classification. Advanced NLP, source crawlers, forecasting models, GANs, experiment tracking, and deployment are not part of the current implementation.
