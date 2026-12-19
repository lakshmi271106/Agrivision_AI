from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from agrivision.disease import validate_image
from agrivision.explorer import cluster_rows, missing_summary, resampled_series
from agrivision.knowledge import extract_passages, retrieve
from agrivision.yield_model import evaluate_regressors, read_csv_bytes
from scripts.export_plantvillage import _grouped_split
from scripts.train_disease import _balanced_demo_indices


def test_csv_reader_validates_upload():
    frame = read_csv_bytes(b"year,yield\n2020,2.4\n2021,2.8\n")
    assert list(frame.columns) == ["year", "yield"]
    with pytest.raises(ValueError, match="empty"):
        read_csv_bytes(b"")
    with pytest.raises(ValueError, match="unique"):
        read_csv_bytes(b"x,x\n1,2\n")


def test_yield_comparison_excludes_target_and_evaluates_models():
    frame = pd.DataFrame({"rainfall": range(20), "crop": ["wheat", "rice"] * 10, "yield": [float(i * 2 + 1) for i in range(20)]})
    metrics, predictions = evaluate_regressors(frame, "yield", excluded_features=[])
    assert {"Mean baseline", "Linear Regression", "Random Forest"}.issubset(predictions.columns)
    assert {"MAE", "RMSE", "R²"}.issubset(metrics.columns)
    assert len(predictions) == 4


def test_yield_errors_for_too_few_rows_and_no_features():
    with pytest.raises(ValueError, match="At least 5"):
        evaluate_regressors(pd.DataFrame({"yield": [1, 2, 3, 4]}), "yield")
    with pytest.raises(ValueError, match="at least one feature"):
        evaluate_regressors(pd.DataFrame({"yield": range(6)}), "yield")


def test_explorer_missing_values_clusters_and_time_series():
    frame = pd.DataFrame({"a": [1, 2, 3, 10, 11, 12], "b": [1, 2, 2, 10, 11, 10], "date": pd.date_range("2024-01-01", periods=6, freq="MS"), "yield": [1, None, 3, 4, 5, 6]})
    assert missing_summary(frame).loc["yield", "missing"] == 1
    labels = cluster_rows(frame, ["a", "b"], clusters=2)
    assert labels.nunique() == 2
    series = resampled_series(frame, "date", "yield", "ME")
    assert len(series) == 5


def test_image_validation_accepts_real_png_and_rejects_invalid_bytes():
    output = BytesIO()
    Image.new("RGB", (64, 64), color="green").save(output, format="PNG")
    assert validate_image(output.getvalue()).size == (64, 64)
    with pytest.raises(ValueError, match="valid supported image"):
        validate_image(b"not an image")


def test_knowledge_retrieval_returns_source_reference():
    passages = extract_passages([("soil-guide.txt", b"Soil sampling should follow a consistent field pattern. Submit the composite sample to a laboratory.")])
    result = retrieve("How should a soil sample be collected?", passages)
    assert result
    assert result[0][0].source == "soil-guide.txt"
    assert "Soil sampling" in result[0][0].text


def test_stylesheet_contains_responsive_agricultural_theme():
    css_path = Path(__file__).resolve().parents[1] / "assets" / "styles.css"
    css = css_path.read_text(encoding="utf-8")
    assert ".app-hero" in css
    assert ".module-card" in css
    assert "section[data-testid=\"stSidebar\"]" in css
    assert "@media" in css


def test_plantvillage_export_split_keeps_leaf_groups_disjoint():
    groups = {
        "apple": {f"apple-leaf-{i}": [f"apple-{i}-a.jpg", f"apple-{i}-b.jpg"] for i in range(10)},
        "tomato": {f"tomato-leaf-{i}": [f"tomato-{i}-a.jpg", f"tomato-{i}-b.jpg"] for i in range(10)},
    }
    splits = _grouped_split(groups, validation_fraction=0.1, test_fraction=0.2)
    assert set(splits) == {"train", "val", "test"}
    all_images = {image for paths in groups.values() for images in paths.values() for image in images}
    assert {image for paths in splits.values() for image in paths} == all_images
    group_by_image = {image: group for class_groups in groups.values() for group, images in class_groups.items() for image in images}
    groups_by_split = {split: {group_by_image[image] for image in images} for split, images in splits.items()}
    assert not (groups_by_split["train"] & groups_by_split["val"])
    assert not (groups_by_split["train"] & groups_by_split["test"])
    assert not (groups_by_split["val"] & groups_by_split["test"])


def test_disease_demo_subset_caps_total_samples_and_balances_two_classes():
    targets = [0] * 100 + [1] * 100
    selected = {
        split: _balanced_demo_indices(targets, total_samples=50, split=split)
        for split in ("train", "val", "test")
    }
    assert [len(selected[split]) for split in ("train", "val", "test")] == [30, 10, 10]
    for indices in selected.values():
        counts = [sum(targets[index] == class_id for index in indices) for class_id in (0, 1)]
        assert max(counts) - min(counts) <= 1





