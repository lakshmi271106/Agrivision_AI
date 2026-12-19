# Dataset and source instructions

No datasets or trained weights are bundled. Record the exact download/version, access date, license terms, and any preprocessing in your project notes before using external data. These links were checked on 2026-10-26; source pages and terms may change.

## Crop yield CSV

The app accepts a user-provided CSV with one observation per row. Select a numeric yield measure as the target. Useful feature columns may include crop, location, season/year, rainfall, temperature, and soil measures if they are documented and available at prediction time.

FAOSTAT is an official source of country-level agriculture statistics and supports downloadable CSV/JSON and API access through its developer portal: [FAOSTAT](https://faostat.fao.org/) and [FAOSTAT API portal announcement](https://www.fao.org/statistics/highlights-archive/highlights-detail/faostat-launches-a-new-api-developer-portal-to-make-data-access-easier/en). Choose a relevant crops domain/table and inspect its metadata and units before export. Country/year/item aggregates have different meaning and granularity than farm/field-level records.

Do not include production and harvested area as predictors for a yield target derived from production / area; that gives the model the answer algebraically. Exclude post-harvest values, duplicate target encodings, and identifiers that reveal the outcome. The current app uses a random row split for quick exploration; for repeated years, locations, farms, or spatial observations, use a grouped or time-based holdout outside this basic UI before claiming generalization.

## Leaf disease images

The [PlantVillage Dataset repository](https://github.com/spMohanty/PlantVillage-Dataset) describes 54,306 images across 14 crop species and 26 diseases and links a Hugging Face copy with train/test splits that preserve leaf grouping. The linked Hugging Face dataset card currently states CC BY-SA 3.0; review the current [dataset card](https://huggingface.co/datasets/mohanty/PlantVillage) and attribution/share-alike terms before use. Follow the citation instructions in the source repository and original [Mohanty et al. paper](https://doi.org/10.3389/fpls.2016.01419).

PlantVillage is a controlled-image benchmark and does not establish reliability on phone photos in field conditions. Prefer a group-aware train/validation/test split where images of the same leaf or plant stay together. Test on separately collected local field images before making any practical claim. Never interpret this project's class score as a confirmed diagnosis or treatment recommendation.

### Expected folder layout and training

The project includes an exporter that downloads the color image archive and its split lists directly from Hugging Face. This avoids relying on the Hub's auto-converted text-only view. It groups all listed images by `leaf_id` and creates deterministic, class-stratified train/validation/test partitions. The exporter uses this group-based re-split because the current source lists were observed to share 227 leaf IDs; it does not claim to preserve the source test partition. It refuses to overwrite a non-empty destination. Dataset download is large (the dataset page currently reports about 2.2 GB); the exported image folders need additional disk space. Review the license before running it. Do not commit images or weights.

```text
data/leaf_disease/
  train/<class-name>/*.jpg
  val/<class-name>/*.jpg
  test/<class-name>/*.jpg
```

From an activated project environment:

```powershell
python -m pip install -e ".[data,vision]"
python scripts/export_plantvillage.py --output data/leaf_disease --validation-fraction 0.1 --test-fraction 0.2
python scripts/train_disease.py --data-dir data/leaf_disease --output models/disease_resnet18.pt --epochs 8
```

The script selects the checkpoint with the lowest validation loss and reports classification metrics on the separate test folder. `--pretrained` optionally requests torchvision's ResNet18 weights and requires a network download on first use. Without it, the CNN starts from random weights. The training/evaluation script has not been run on a real dataset in this repository.

## Knowledge assistant source files

Upload relevant official extension, agriculture ministry, FAO, USDA, ICAR, or peer-reviewed materials as TXT, Markdown, or PDF. The assistant performs local TF-IDF passage retrieval and displays the uploaded filename and PDF page where available. It does not answer from general model knowledge or create a source list for you. Similarity scores indicate lexical relevance, not factual confidence. Review the source publication yourself. PDFs require the optional `pdf` extra.
