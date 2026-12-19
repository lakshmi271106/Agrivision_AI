"""Download PlantVillage and export leaf-grouped image folders."""

from __future__ import annotations

import argparse
import json
import random
import zipfile
from collections import defaultdict
from io import BytesIO
from pathlib import Path

from PIL import Image


REPOSITORY = "mohanty/PlantVillage"


def _leaf_id(image_path: str, leaf_map: dict) -> tuple[str, str]:
    """Return class and source leaf-group id for a path from the dataset lists."""
    parts = image_path.split("/")
    if len(parts) < 4 or parts[0] != "raw" or parts[1] != "color":
        raise ValueError(f"Unexpected PlantVillage image path: {image_path!r}")
    class_name, filename = parts[2], parts[3]
    identifier = filename.replace("_final_masked", "")
    if "___" in identifier:
        identifier = identifier.split("___")[-1]
    identifier = identifier.split("copy")[0]
    for suffix in (".jpg", ".JPG", ".png", ".PNG"):
        identifier = identifier.replace(suffix, "")
    identifier = identifier.strip()
    candidates = leaf_map.get(identifier.lower(), [])
    if len(candidates) == 1:
        group_id = candidates[0]
    else:
        group_id = next((candidate for candidate in candidates if class_name in candidate), f"fallback_{identifier}")
    return class_name, str(group_id)


def _grouped_split(
    groups_by_class: dict[str, dict[str, list[str]]],
    validation_fraction: float,
    test_fraction: float,
) -> dict[str, list[str]]:
    """Split complete leaf groups into deterministic, class-stratified folders."""
    rng = random.Random(42)
    result = {"train": [], "val": [], "test": []}
    for class_name, groups in sorted(groups_by_class.items()):
        group_ids = sorted(groups)
        if len(group_ids) < 3:
            raise SystemExit(f"Class {class_name!r} has fewer than three distinct leaf groups; cannot make train/val/test splits.")
        rng.shuffle(group_ids)
        test_count = min(len(group_ids) - 2, max(1, round(len(group_ids) * test_fraction)))
        val_count = min(len(group_ids) - test_count - 1, max(1, round(len(group_ids) * validation_fraction)))
        assignments = {
            "test": set(group_ids[:test_count]),
            "val": set(group_ids[test_count:test_count + val_count]),
        }
        assignments["train"] = set(group_ids) - assignments["test"] - assignments["val"]
        for split, selected_groups in assignments.items():
            for group_id in selected_groups:
                result[split].extend(groups[group_id])
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/leaf_disease"))
    parser.add_argument("--validation-fraction", type=float, default=0.1)
    parser.add_argument("--test-fraction", type=float, default=0.2)
    args = parser.parse_args()
    if not 0.05 <= args.validation_fraction <= 0.3:
        parser.error("validation fraction must be between 0.05 and 0.30")
    if not 0.05 <= args.test_fraction <= 0.3 or args.validation_fraction + args.test_fraction >= 0.8:
        parser.error("test fraction must be between 0.05 and 0.30, and validation plus test fractions must total less than 0.8")

    try:
        from huggingface_hub import hf_hub_download
    except ImportError as exc:
        raise SystemExit("Install dataset download support with `python -m pip install -e \".[data]\"`.") from exc

    root = args.output
    if root.exists() and any(root.iterdir()):
        raise SystemExit(f"Output folder {root} is not empty. Choose a new folder to avoid overwriting data.")

    print("Downloading PlantVillage image archive (about 2.2 GB) and split metadata...")
    archive_path = hf_hub_download(REPOSITORY, "data.zip", repo_type="dataset")
    train_list_path = hf_hub_download(REPOSITORY, "splits/color_train.txt", repo_type="dataset")
    test_list_path = hf_hub_download(REPOSITORY, "splits/color_test.txt", repo_type="dataset")
    leaf_map_path = hf_hub_download(REPOSITORY, "leaf_grouping/leaf-map.json", repo_type="dataset")

    train_paths = [line.strip() for line in Path(train_list_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    test_paths = [line.strip() for line in Path(test_list_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    leaf_map = json.loads(Path(leaf_map_path).read_text(encoding="utf-8"))
    if not train_paths or not test_paths:
        raise SystemExit("PlantVillage color train/test lists were empty; check the dataset files and try again.")

    group_class: dict[str, str] = {}
    groups_by_class: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    class_by_path: dict[str, str] = {}
    group_by_path: dict[str, str] = {}
    all_paths = list(dict.fromkeys(train_paths + test_paths))
    for image_path in all_paths:
        class_name, group_id = _leaf_id(image_path, leaf_map)
        class_by_path[image_path] = class_name
        group_by_path[image_path] = group_id
        previous_class = group_class.setdefault(group_id, class_name)
        if previous_class != class_name:
            raise SystemExit(f"Leaf group {group_id!r} appears under multiple classes; inspect source metadata.")
        groups_by_class[class_name][group_id].append(image_path)

    source_overlap = {group_by_path[path] for path in train_paths} & {group_by_path[path] for path in test_paths}
    if source_overlap:
        print(f"Source split lists share {len(source_overlap)} leaf IDs. Rebuilding group-separated train/val/test splits from all images to prevent leakage.")
    else:
        print("Creating deterministic group-separated train/val/test splits from the supplied color image lists.")
    split_paths = _grouped_split(groups_by_class, args.validation_fraction, args.test_fraction)

    split_dirs = {name: root / name for name in ("train", "val", "test")}
    for split_dir in split_dirs.values():
        split_dir.mkdir(parents=True, exist_ok=True)

    counts = {name: 0 for name in split_dirs}
    try:
        with zipfile.ZipFile(archive_path) as archive:
            archive_names = set(archive.namelist())
            missing = set(all_paths) - archive_names
            if missing:
                examples = ", ".join(sorted(missing)[:3])
                raise SystemExit(f"Dataset archive is missing {len(missing)} listed images (for example: {examples}).")

            print("Exporting color leaf images into train/val/test class folders...")
            for split, paths in split_paths.items():
                for index, image_path in enumerate(paths):
                    class_name = class_by_path[image_path]
                    destination = split_dirs[split] / class_name / f"{split}-{index:06d}.jpg"
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with Image.open(BytesIO(archive.read(image_path))) as image:
                        image.convert("RGB").save(destination, format="JPEG", quality=95)
                    counts[split] += 1
    except zipfile.BadZipFile as exc:
        raise SystemExit("Downloaded PlantVillage archive is not a valid ZIP file; remove its Hugging Face cache copy and retry.") from exc

    print(f"Exported images to {root}: {counts}")
    print("All images from the same leaf group were assigned to one split.")
    print("Review the dataset license and cite PlantVillage and its source paper when using these images.")


if __name__ == "__main__":
    main()
