# AgriVision AI — Intelligent Crop Guardian

An educational agricultural analysis app built with Python and Streamlit. It compares yield regressors on user-provided CSVs, explores agricultural tables, validates leaf images, optionally runs a locally trained classifier, and retrieves passages from documents you upload. It ships with no dataset, model weights, API key, or guaranteed diagnosis/advice.

## Run on Windows

Install 64-bit Python 3.12, then open PowerShell in this repository:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m streamlit run app.py
```

Open the URL Streamlit prints (typically `http://localhost:8501`). If PowerShell blocks venv activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that same PowerShell session, then activate again.

Optional features:

```powershell
python -m pip install -e ".[xgboost]"  # Adds XGBoost to the yield model comparison
python -m pip install -e ".[vision]"   # Enables CNN training/inference (PyTorch)
python -m pip install -e ".[pdf]"      # Enables PDF extraction for the knowledge assistant
python -m pip install -e ".[data]"     # Enables the PlantVillage dataset exporter
```

Run the automated tests with `python -m pytest`.

## Modules
The overview is an image-led dashboard with responsive module cards and a custom sidebar. Its agricultural photographs are served from Unsplash, so an internet connection is needed to display those images. The photo links and credits are shown on the overview; sources include [the field hero photo](https://unsplash.com/photos/an-aerial-view-of-a-field-of-crops-under-a-cloudy-sky-f6mUr1kkQPo), [crop rows](https://unsplash.com/photos/aerial-view-of-agricultural-fields-with-harvested-crops-lhKMILOsHtQ), [maize leaves](https://unsplash.com/photos/green-leaf-plant-during-daytime-_hFRdu4m04o), and [a farmer at work](https://unsplash.com/photos/farmer-tending-crops-under-an-umbrella-in-a-field-CNmwdjO06oo).

- **Crop Yield Prediction:** upload a CSV, choose a numeric yield target, exclude risk/leakage columns, and compare a mean baseline, Linear Regression, Random Forest, and optional XGBoost using MAE, RMSE, and R².
- **Agricultural Data Explorer:** missingness, schema/statistics, numeric charts, correlations, exploratory K-Means, and date-based monthly/quarterly/yearly aggregates.
- **Leaf Disease Detection:** checks uploaded image size and format. Inference is enabled only when a compatible local ResNet18 checkpoint exists. See dataset layout and training command below.
- **Knowledge Assistant:** local TF-IDF retrieval from uploaded TXT, Markdown, and optional PDF sources. Results display source filename and PDF page. It returns evidence passages rather than generated claims.

## Train leaf classifier

Review [dataset source, licensing, and limitations](docs/DATASETS_AND_SOURCES.md). The documented PlantVillage exporter downloads the source dataset and creates group-separated training, validation, and test folders:

```text
data/leaf_disease/train/<class>/image.jpg
data/leaf_disease/val/<class>/image.jpg
data/leaf_disease/test/<class>/image.jpg
```

Then install `.[vision]` and run:

```powershell
python -m pip install -e ".[data,vision]"
python scripts/export_plantvillage.py --output data/leaf_disease --validation-fraction 0.1
python scripts/train_disease.py --data-dir data/leaf_disease --output models/disease_resnet18.pt --epochs 8
```

The script uses validation loss to select a checkpoint and writes test evaluation to a neighboring `.evaluation.json`. `--pretrained` optionally loads torchvision ResNet18 weights online. Do not use model predictions as confirmed diagnoses or treatment instructions.

For a quick pipeline demonstration, limit training to 50 images total across two classes and all three splits:

```powershell
python scripts/train_disease.py --data-dir data/leaf_disease --output models/disease_resnet18.pt --epochs 2 --max-samples 50
```

That uses 30 images for training and 10 each for validation and test. It demonstrates the code path only; scores from this tiny two-class subset are not useful performance evidence. Without `--max-samples`, the script uses the full dataset.

## Data and evaluation discipline

Inspect [dataset instructions](docs/DATASETS_AND_SOURCES.md) and [evaluation notes](docs/MODEL_EVALUATION.md) before interpreting metrics. The yield interface uses a random row split; use group/time-based evaluation for repeated farms, locations, or years. Exclude post-outcome variables and identifiers. The included tests use tiny synthetic fixtures only to test code behavior; they are not model-performance evidence.

Datasets, `.venv`, model checkpoints, `.env`, and Streamlit secrets are ignored by Git. The current app holds uploaded data and trained yield models in memory for the current session/run; it does not persist user CSVs or yield model artifacts.

## Project layout

```text
app.py                         Streamlit entry point and module UI
assets/styles.css             responsive green theme, sidebar, cards, forms, and tables
src/agrivision/                reusable yield, exploration, vision, and retrieval logic
scripts/train_disease.py       CNN training and held-out evaluation
tests/                         automated behavior and smoke tests
docs/DATASETS_AND_SOURCES.md   data acquisition, licenses, structure, limitations
docs/MODEL_EVALUATION.md       split and metric interpretation
docs/PROGRESS.md               implementation and verification log
```


