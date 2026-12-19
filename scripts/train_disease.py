"""Train/evaluate a ResNet18 leaf classifier on explicit train/val/test folders."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def _balanced_demo_indices(targets: list[int], total_samples: int, split: str) -> list[int]:
    """Choose a deterministic, balanced subset from the first two classes."""
    if total_samples < 12:
        raise ValueError("A demo subset needs at least 12 images to include two classes in all three splits.")
    split_sizes = {"train": round(total_samples * 0.6), "val": round(total_samples * 0.2)}
    split_sizes["test"] = total_samples - split_sizes["train"] - split_sizes["val"]
    if split not in split_sizes:
        raise ValueError(f"Unknown data split: {split}")
    count = split_sizes[split]
    quotas = [count // 2, count // 2]
    quotas[0] += count % 2
    selected: list[int] = []
    rng = random.Random(42 + sum(ord(char) for char in split))
    for class_id, quota in enumerate(quotas):
        candidates = [index for index, target in enumerate(targets) if target == class_id]
        if len(candidates) < quota:
            raise ValueError(f"The {split} split needs {quota} images from class {class_id}, but only {len(candidates)} are available.")
        rng.shuffle(candidates)
        selected.extend(candidates[:quota])
    return selected


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data/leaf_disease"))
    parser.add_argument("--output", type=Path, default=Path("models/disease_resnet18.pt"))
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--learning-rate", type=float, default=0.0003)
    parser.add_argument("--max-samples", type=int, default=None, help="Quick demo subset size across two classes and all splits; not performance evidence.")
    parser.add_argument("--pretrained", action="store_true", help="Use torchvision ResNet18 weights (download required on first use).")
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1 or args.image_size < 32 or args.learning_rate <= 0:
        parser.error("epochs, batch size and learning rate must be positive; image size must be at least 32")
    if args.max_samples is not None and args.max_samples < 12:
        parser.error("--max-samples must be at least 12 so both classes appear in all three splits")

    try:
        import torch
        from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
        from torch import nn
        from torch.utils.data import DataLoader, Subset
        from torchvision import datasets, models, transforms
    except ImportError as exc:
        raise SystemExit("Install the optional vision dependencies with `python -m pip install -e \".[vision]\"`.") from exc

    root = args.data_dir
    required = [root / split for split in ("train", "val", "test")]
    absent = [str(path) for path in required if not path.is_dir()]
    if absent:
        raise SystemExit("Missing split folder(s): " + ", ".join(absent) + ". See docs/DATASETS_AND_SOURCES.md.")
    mean, std = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]
    train_transform = transforms.Compose([
        transforms.Resize((args.image_size, args.image_size)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ToTensor(),
        transforms.Normalize(mean, std),
    ])
    eval_transform = transforms.Compose([
        transforms.Resize((args.image_size, args.image_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean, std),
    ])
    train_full = datasets.ImageFolder(root / "train", transform=train_transform)
    val_full = datasets.ImageFolder(root / "val", transform=eval_transform)
    test_full = datasets.ImageFolder(root / "test", transform=eval_transform)
    all_classes = train_full.classes
    for name, dataset in (("validation", val_full), ("test", test_full)):
        if dataset.classes != all_classes:
            raise SystemExit(f"{name} class folders must match train exactly. Train: {all_classes}; {name}: {dataset.classes}")
    if len(all_classes) < 2 or any(not len(dataset) for dataset in (train_full, val_full, test_full)):
        raise SystemExit("Each split needs images, with at least two matching class folders.")

    if args.max_samples is None:
        classes = all_classes
        train_data, val_data, test_data = train_full, val_full, test_full
    else:
        classes = all_classes[:2]
        try:
            train_data = Subset(train_full, _balanced_demo_indices(train_full.targets, args.max_samples, "train"))
            val_data = Subset(val_full, _balanced_demo_indices(val_full.targets, args.max_samples, "val"))
            test_data = Subset(test_full, _balanced_demo_indices(test_full.targets, args.max_samples, "test"))
        except ValueError as exc:
            raise SystemExit(f"Cannot create requested demo subset: {exc}") from exc

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    generator = torch.Generator().manual_seed(42)
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True, num_workers=0, generator=generator)
    val_loader = DataLoader(val_data, batch_size=args.batch_size, shuffle=False, num_workers=0)
    test_loader = DataLoader(test_data, batch_size=args.batch_size, shuffle=False, num_workers=0)
    weights = models.ResNet18_Weights.DEFAULT if args.pretrained else None
    model = models.resnet18(weights=weights)
    model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    best_val_loss = float("inf")
    best_state = None
    best_epoch = 0

    print(
        f"Starting ResNet18 training on {device}: "
        f"{len(train_data):,} train, {len(val_data):,} validation, "
        f"{len(test_data):,} test images across {len(classes)} classes.",
        flush=True,
    )
    if args.max_samples is not None:
        print(f"Quick demo classes: {', '.join(classes)}. Results from this tiny subset are not performance evidence.", flush=True)
    progress_every = max(1, len(train_loader) // 20)

    for epoch in range(args.epochs):
        model.train()
        train_loss = 0.0
        for batch_index, (images, labels) in enumerate(train_loader):
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad(set_to_none=True)
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            train_loss += loss.item() * len(labels)
            if (batch_index + 1) % progress_every == 0 or batch_index + 1 == len(train_loader):
                print(
                    f"Epoch {epoch + 1}/{args.epochs}: "
                    f"training batch {batch_index + 1}/{len(train_loader)}",
                    flush=True,
                )
        model.eval()
        val_loss = 0.0
        print(f"Epoch {epoch + 1}/{args.epochs}: validating...", flush=True)
        with torch.inference_mode():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                val_loss += criterion(model(images), labels).item() * len(labels)
        val_loss /= len(val_data)
        print(f"Epoch {epoch + 1}/{args.epochs} · train loss {train_loss / len(train_data):.4f} · validation loss {val_loss:.4f}", flush=True)
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_epoch = epoch + 1
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}

    assert best_state is not None
    model.load_state_dict(best_state)
    model.eval()
    all_true, all_pred = [], []
    with torch.inference_mode():
        for images, labels in test_loader:
            predicted = model(images.to(device)).argmax(dim=1).cpu().tolist()
            all_pred.extend(predicted)
            all_true.extend(labels.tolist())
    report = classification_report(all_true, all_pred, labels=list(range(len(classes))), target_names=classes, output_dict=True, zero_division=0)
    matrix = confusion_matrix(all_true, all_pred, labels=list(range(len(classes)))).tolist()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"model_state": best_state, "classes": classes, "image_size": args.image_size}, args.output)
    report_path = args.output.with_suffix(".evaluation.json")
    report_path.write_text(json.dumps({
        "accuracy": accuracy_score(all_true, all_pred),
        "classification_report": report,
        "confusion_matrix": matrix,
        "classes": classes,
        "train_images": len(train_data),
        "validation_images": len(val_data),
        "test_images": len(test_data),
        "selected_epoch_by_validation_loss": best_epoch,
        "pretrained_weights": bool(args.pretrained),
        "warning": "Held-out metrics reflect this dataset and split only; field generalization is not established.",
    }, indent=2), encoding="utf-8")
    print(f"Saved checkpoint: {args.output}")
    print(f"Saved held-out test evaluation: {report_path}")
    print(f"Test accuracy (dataset-specific): {accuracy_score(all_true, all_pred):.4f}")


if __name__ == "__main__":
    main()
