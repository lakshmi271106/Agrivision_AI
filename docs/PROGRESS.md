# Progress log

## Initial repository setup

- The starter contained `app.py`, a minimal test, and initial project metadata/docs. No `AGENTS.md` was present.
- The environment exposes bundled CPython 3.12.14; the active verification environment is the ignored project `.venv`.

## Application and visual implementation — 2026-10-26 to 2026-10-27

### Implemented

- Replaced the starter page with a sidebar-based Streamlit app with overview, yield, explorer, leaf disease, and knowledge retrieval modules.
- Added CSV limits/validation and a yield evaluation pipeline: mean baseline, Linear Regression, Random Forest, optional XGBoost, train-only preprocessing, and MAE/RMSE/R² on a held-out split.
- Added missing-value, descriptive-statistics, numeric-chart, correlation, scaled K-Means, and time-series aggregation functions.
- Added safe JPEG/PNG/WebP validation and optional ResNet18 inference from a local checkpoint.
- Added a PlantVillage downloader/exporter that preserves the source train/test split and groups validation IDs by leaf ID, a ResNet18 train/validation/test script, and JSON classification metrics output.
- Added TF-IDF retrieval over user-uploaded TXT/Markdown/PDF documents with source filename and PDF page references; PDF extraction is optional.
- Added dataset/source and model-evaluation documentation, optional dependency extras, and a complete Windows README.
- Added a local responsive CSS theme for the app canvas, sidebar navigation, controls, alerts, data tables, and overview cards.
- Kept datasets, model weights, API secrets, and venv out of Git by default. No paid API key is used.

### Decisions and limitations

- No real datasets or model weights were downloaded or committed; no agricultural performance metric or prediction is claimed.
- Yield results use the uploaded dataset and a random row split; grouped/spatial/time split validation remains a user responsibility documented in the app and evaluation guide.
- XGBoost and PyTorch are optional extras and were not installed in the verification environment. XGBoost integration is conditional on import. PyTorch training/inference requires the `vision` extra and the disease workflow has not been run on a real dataset.
- The knowledge assistant retrieves source passages rather than generating free-form claims. Users supply and review official agricultural source documents.
- PlantVillage acquisition instructions identify the Hugging Face card's current CC BY-SA 3.0 terms and ask users to re-check them before use.

### Commands and test results

- `python -m pip install -e ".[dev]"` — passed under bundled CPython 3.12.14; installed Streamlit 1.66.1, pandas 3.1.0, NumPy 2.5.4, scikit-learn 1.9.1, matplotlib 3.11.2, and Pillow 13.0.0.
- `python -m pytest -q -p no:cacheprovider` — **7 passed** after the styling change. Tests cover CSV checks, regression evaluation, explorer helpers, image validation, source-grounded retrieval, and stylesheet structure. Tiny synthetic fixtures are used only for software behavior checks.
- `python -m compileall -q app.py src scripts tests` — passed.
- `python -m streamlit version` — Streamlit 1.66.1.
- The Streamlit AppTest runner stalled with the injected CSS in this desktop test environment, so the final suite checks app logic helpers and the CSS asset separately. A live browser verification could not connect because the local app server was not running and this shell environment blocks local socket access.

### Next

- Install optional extras and obtain a permitted dataset to exercise the XGBoost and image-training paths.
- Test the app manually with a representative real CSV, a separately held-out image dataset, and trusted reference files before making any domain-performance claims.






## Image-led dashboard redesign — 2026-10-27

- Reworked the overview into a product-style dashboard with a field-photo hero, four image-led module cards, succinct feature descriptions, responsive layouts, a status strip, and card-to-module navigation.
- Added project-specific styling for the visual hierarchy, sidebar, image cards, controls, tables, and mobile breakpoints. Updated the CSS structure test to assert `.app-hero` and `.module-card`.
- Photo sources are linked and credited on the dashboard and in README. The photos are remotely hosted and require internet access.
- Verification: suite and compile check are being rerun after updating the stale CSS selector assertion. A live browser render could not be inspected because the local app port refused the in-app browser connection.
- Final verification for this visual update: `python -m pytest -q -p no:cacheprovider` — **7 passed**; `python -m compileall -q app.py src scripts tests` — **passed**. Git diff checks were unavailable because this workspace folder has no `.git` directory.

## Disease training demo option — 2026-11-29

- Added `--max-samples` for a small, balanced two-class training demonstration. A 50-image run uses 30 train, 10 validation, and 10 test samples and explicitly warns that its metrics are not performance evidence.
- Added batch-level training progress output and validation status messages.
- Added tests for grouped exporter splits and the balanced demo subset. Verification: `python -m pytest -q -p no:cacheprovider` — 9 passed; `python -m compileall -q app.py src scripts tests` — passed.
