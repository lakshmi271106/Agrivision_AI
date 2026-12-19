# Model evaluation guide

## Yield regression

The UI holds out the selected test fraction using a reproducible random split (seed 42), fits preprocessing only on training data via scikit-learn pipelines, and evaluates the mean-only `DummyRegressor`, Linear Regression, and Random Forest on the same held-out rows. XGBoost is included only when the optional dependency is installed. MAE and RMSE are in the target's units; R² is unitless and can be negative. Inspect target units and baseline performance before interpreting a score.

The UI excludes the selected target from features. Users must also remove IDs, target derivatives, post-outcome features, and inappropriate temporal or geographic proxies. Random row splits can overstate performance for grouped, spatial, or temporal data; use an appropriate group/time split for a research result. The app does not persist models or metrics.

## Image classification

The optional ResNet18 script trains on `train`, selects the checkpoint using `val` loss, and reports accuracy, per-class precision/recall/F1, and confusion matrix on `test`. Keep images of the same physical leaf/plant together to avoid duplicate-image leakage. Dataset-level metrics do not validate field performance. Evaluate on separately collected local field images and report class balance, split method, and limitations. No measured results are claimed here because no training dataset was provided.

The `--max-samples 50` option is a fast pipeline demonstration: it selects a balanced 2-class subset, with 30 training, 10 validation, and 10 test images. It is too small and narrow to support disease detection claims; the full dataset remains the default.

## Exploratory methods

K-Means uses median imputation and standard scaling; cluster IDs are arbitrary and are not agronomic classes. Time-series charts aggregate numeric values by monthly, quarterly, or yearly mean; they are descriptive and do not constitute forecasts. Missingness, distributions, and correlations should guide data-quality review, not causal conclusions.
